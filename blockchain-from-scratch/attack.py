"""
The thief. He pays you, waits for the goods, and shows a longer branch without the payment.

`share` is the part of all computing power that he has, from 0 to 1.
"""


def catch_up(share, behind):
    """The chance that he ever makes up for `behind` blocks. Each new block is his with chance `share`.

    With half of the power or more, he always gets there. Otherwise (share / rest) ** behind.
    """
    # TODO: stage 49: The race
    raise NotImplementedError("catch_up")


def risk(share, confirmations):
    """The chance that he wins, if you wait for so many confirmations, 1 or more.

    While the others find z blocks, he finds k. The chance is rest ** z for k = 0, and for
    each next k it is the one before times share * (z + k) / (k + 1), with the old k.
    Then he must get one block ahead, so he is z + 1 - k behind. With k > z he has won.
    For more than 1000 confirmations these decimal numbers are not exact enough.
    """
    # TODO: stage 50: Is it safe now?
    raise NotImplementedError("risk")


def wait_for(share, limit):
    """The smallest number of confirmations, from 1 on, with a risk below `limit`.

    None if he has half of the power or more.
    """
    # TODO: stage 51: How long should I wait?
    raise NotImplementedError("wait_for")


def race(share, confirmations, random):
    """One attack, played with chance: does he win? He gives up when he is 50 blocks behind.

    Each new block is his if random.random() < share. First the others need `confirmations`.
    """
    # TODO: stage 52: Play it
    raise NotImplementedError("race")
