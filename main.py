"""Momentum-and-flow paper trader for the pump.fun 6h replay.

Idea: most fresh pump.fun coins die within minutes, but the ones that run
show it early -- several distinct buyers, buy volume dwarfing sell volume,
and a price that climbs in steps rather than one vertical candle. This bot
watches the trade flow of every coin it sees, buys only that pattern while
the coin is still small enough to have room, sizes each order to the 1%
reserve cap, and exits mechanically: take profit, trailing stop, hard stop,
or a time stop when the move stalls. It also keeps count of distinct coins
traded and relaxes its entry bar late in the window so the 20-coin minimum
is met with round trips, not with one big bet.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot

SOL = 1_000_000_000
WINDOW_SLOTS = 54_000          # six hours at roughly 0.4s per slot
MIN_BUY = 12_000_000           # a hair above the 0.01 SOL round-trip floor
MAX_TICKET = 600_000_000       # never more than 0.6 SOL in one coin
FLOW_DECAY = 0.90              # per batch, so flow means "the last minute or so"


class Coin:
    __slots__ = ("buy_flow", "sell_flow", "buyers", "prices", "last_slot",
                 "peak", "entry_slot", "entry_price", "sold_at")

    def __init__(self):
        self.buy_flow = 0.0
        self.sell_flow = 0.0
        self.buyers = set()
        self.prices = []       # (slot, price) samples, newest last
        self.last_slot = -1
        self.peak = 0.0
        self.entry_slot = -1
        self.entry_price = 0.0
        self.sold_at = -10**9


coins = {}
traded = set()                 # mints we have bought at least once
start_slot = None


def price_of(curve):
    if curve.virtual_token_reserves <= 0:
        return 0.0
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def watch(state, batch):
    """Fold this batch's trades into per-coin flow and price samples."""
    touched = []
    slot = batch["slot"]
    for event in batch["events"]:
        if event["event"] != "TradeEvent":
            continue
        mint = event["mint"]
        coin = coins.get(mint)
        if coin is None:
            coin = coins[mint] = Coin()
        if coin.last_slot != slot:
            coin.buy_flow *= FLOW_DECAY
            coin.sell_flow *= FLOW_DECAY
            if len(coin.buyers) > 64:
                coin.buyers.clear()
            coin.last_slot = slot
            touched.append(mint)
        amount = int(event["sol_amount"]) / SOL
        if event["is_buy"]:
            coin.buy_flow += amount
            coin.buyers.add(event["user"])
        else:
            coin.sell_flow += amount
    for mint in touched:
        curve = state.curves.get(mint)
        if curve is None:
            continue
        price = price_of(curve)
        if price <= 0:
            continue
        coin = coins[mint]
        if not coin.prices or coin.prices[-1][0] < slot:
            coin.prices.append((slot, price))
            if len(coin.prices) > 240:
                del coin.prices[:120]
    return touched


def momentum(coin, slot, span):
    """Price change over roughly the last `span` slots, or None if unknown."""
    if len(coin.prices) < 2:
        return None
    now = coin.prices[-1][1]
    for old_slot, old_price in coin.prices:
        if old_slot >= slot - span:
            if old_price > 0 and slot - old_slot >= span // 3:
                return now / old_price - 1.0
            return None
    return None


def exit_orders(state, slot, elapsed):
    orders = []
    for mint, holding in list(state.positions.items()):
        coin = coins.get(mint)
        curve = state.curves.get(mint)
        if coin is None or curve is None or curve.complete:
            continue
        price = price_of(curve)
        if price <= 0 or coin.entry_price <= 0:
            continue
        coin.peak = max(coin.peak, price)
        gain = price / coin.entry_price - 1.0
        held = slot - coin.entry_slot
        flow_flip = coin.sell_flow > coin.buy_flow * 1.5 and coin.sell_flow > 0.3
        reason = None
        if elapsed > WINDOW_SLOTS - 2_500:
            reason = "window ending"
        elif gain >= 0.45:
            reason = "take profit"
        elif coin.peak / coin.entry_price >= 1.22 and price < coin.peak * 0.88:
            reason = "trailing stop"
        elif gain <= -0.18:
            reason = "hard stop"
        elif held > 7_500 and gain < 0.05:
            reason = "time stop"
        elif held > 900 and flow_flip and gain < 0.10:
            reason = "flow flipped"
        if reason:
            orders.append({"side": "sell", "mint": mint,
                           "token_amount": holding.token_amount,
                           "max_slippage_bps": 1500})
            coin.sold_at = slot
            coin.entry_price = 0.0
    return orders


def entry_score(state, mint, slot, urgency):
    """Higher is better; None means the coin does not clear the bar."""
    curve = state.curves.get(mint)
    coin = coins.get(mint)
    if curve is None or coin is None or curve.complete:
        return None
    reserve = curve.real_quote_reserves / SOL
    if reserve < 2.0 or reserve > 95.0:
        return None
    cap = state.max_buy_lamports(mint)
    if cap < MIN_BUY:
        return None
    total_flow = coin.buy_flow + coin.sell_flow
    if total_flow <= 0:
        return None
    buy_share = coin.buy_flow / total_flow
    move = momentum(coin, slot, 400)
    if move is None:
        move = 0.0
    # The bar drops as urgency rises so the distinct-coin minimum is met.
    need_share = 0.68 - 0.20 * urgency
    need_flow = 0.45 - 0.35 * urgency
    need_buyers = 4 if urgency < 0.5 else 2
    if buy_share < need_share or coin.buy_flow < need_flow:
        return None
    if len(coin.buyers) < need_buyers:
        return None
    if move < 0.04 - 0.10 * urgency or move > 1.60:
        return None
    if slot - coin.sold_at < 1_500:
        return None
    fresh = 0.0 if mint in traded else 1.0
    return (fresh * 2.0 + buy_share + min(coin.buy_flow, 3.0) * 0.3
            + min(move, 0.8) + min(reserve, 40.0) * 0.01)


def on_batch(state, batch):
    global start_slot
    slot = batch["slot"]
    if start_slot is None:
        start_slot = slot
    elapsed = slot - start_slot
    touched = watch(state, batch)

    # Note fills: remember entry price the first batch a position shows up.
    for mint in state.positions:
        coin = coins.setdefault(mint, Coin())
        if coin.entry_price <= 0:
            curve = state.curves.get(mint)
            if curve is not None:
                coin.entry_price = price_of(curve)
                coin.peak = coin.entry_price
                coin.entry_slot = slot

    orders = exit_orders(state, slot, elapsed)
    selling = {o["mint"] for o in orders}

    distinct = len(traded)
    urgency = 0.0
    if distinct < 24:
        urgency = min(1.0, max(0.0, (elapsed - 12_000) / 30_000))
        if elapsed > 38_000 and distinct < 20:
            urgency = 1.0

    room = state.hello["caps"]["max_open_positions"] - state.committed_position_count()
    room += len(selling)
    if room > 0 and elapsed < WINDOW_SLOTS - 3_000:
        ranked = []
        for mint in touched:
            if mint in state.positions or mint in selling:
                continue
            score = entry_score(state, mint, slot, urgency)
            if score is not None:
                ranked.append((score, mint))
        ranked.sort(reverse=True)
        cash = state.free_cash_lamports()
        for _score, mint in ranked[:room]:
            cap = state.max_buy_lamports(mint)
            ticket = min(cap * 98 // 100, MAX_TICKET, cash // 2)
            if ticket < MIN_BUY:
                continue
            orders.append({"side": "buy", "mint": mint,
                           "quote_lamports": ticket,
                           "max_slippage_bps": 1000})
            traded.add(mint)
            cash -= ticket
    return orders[: state.hello["caps"]["max_orders_per_batch"]]


if __name__ == "__main__":
    makefun_bot.run(on_batch)
