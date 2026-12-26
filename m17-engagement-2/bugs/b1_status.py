"""BUG 1: red/amber/green from the schedule index (done / planned) and the top risk score."""


def status(spi, top_risk):
    if spi > 0.8 or top_risk >= 20: return "RED"
    if spi > 0.95 or top_risk >= 12: return "AMBER"
    return "GREEN"
