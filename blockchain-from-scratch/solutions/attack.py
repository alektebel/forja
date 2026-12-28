"""
The thief. He pays you, waits for the goods, and shows a longer branch without the payment.

`share` is the part of all computing power that he has, from 0 to 1.
"""


def catch_up(share, behind):
    """The chance that he ever makes up for `behind` blocks. Each new block is his with chance `share`.

    With half of the power or more, he always gets there. Otherwise (share / rest) ** behind.
    """
    rest = 1 - share
    return 1.0 if share >= rest or behind <= 0 else (share / rest) ** behind


def risk(share, confirmations):
    """The chance that he wins, if you wait for so many confirmations, 1 or more.

    While the others find z blocks, he finds k. The chance is rest ** z for k = 0, and for
    each next k it is the one before times share * (z + k) / (k + 1), with the old k.
    Then he must get one block ahead, so he is z + 1 - k behind. With k > z he has won.
    For more than 1000 confirmations these decimal numbers are not exact enough.
    """
    z, rest = confirmations, 1 - share
    chance, safe = rest ** z, 0.0
    for k in range(z + 1):
        safe += chance * (1 - catch_up(share, z + 1 - k))
        chance *= share * (z + k) / (k + 1)
    return 1 - safe


def wait_for(share, limit):
    """The smallest number of confirmations, from 1 on, with a risk below `limit`.

    None if he has half of the power or more.
    """
    if share >= 0.5:
        return None
    z = 1
    while risk(share, z) >= limit:
        z += 1
    return z


def race(share, confirmations, random):
    """One attack, played with chance: does he win? He gives up when he is 50 blocks behind.

    Each new block is his if random.random() < share. First the others need `confirmations`.
    """
    honest = his = 0
    while honest < confirmations or honest - 50 < his <= honest:
        if random.random() < share:
            his += 1
        else:
            honest += 1
    return his > honest
