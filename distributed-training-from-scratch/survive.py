"""
Survive: with thousands of machines, one of them breaks every few hours.

DESIGN DECISION — repair the run, or start again?
  CHOSEN: start again from the last checkpoint, with the machines that are left. So a
  checkpoint must be complete or invisible, and must fit any number of machines.
"""

import os
import statistics
import zlib
from pathlib import Path

import numpy as np

from cluster import Died
from copies import weigh
from data import my_rows
from model import Adam, shapes
from one import flatten, gradients, unflatten
from shards import share_update
from talk import all_gather, slices, total


def write(path, arrays):
    """A file with this dict of arrays. Whoever looks sees all of it, or nothing."""
    # TODO: stage 60: All or nothing
    raise NotImplementedError("write")


async def save(me, folder, step, piece):
    """Everybody writes a dict of pieces. When all are there, machine 0 writes `done`."""
    # TODO: stage 61: When is it complete?
    raise NotImplementedError("save")


def newest(folder):
    """The last step with a complete checkpoint, or None."""
    # TODO: stage 62: Where do we go on?
    raise NotImplementedError("newest")


def load(folder, step, rank, size):
    """My piece of a checkpoint. It may have been written by more or fewer machines."""
    # TODO: stage 63: Four wrote, three read
    raise NotImplementedError("load")


async def resume(me, folder, params):
    """Returns (step, flat weights, my Adam): from the checkpoint, or from the start."""
    # TODO: stage 64: As if nothing had happened
    raise NotImplementedError("resume")


async def train(me, layers, params, x, y, folder, steps, batch=12, every=5, lr=0.01):
    """Train up to `steps`, with a checkpoint after each `every`. Returns the flat weights."""
    # TODO: stage 65: The whole training
    raise NotImplementedError("train")


def keep_going(make, size, work, *args):
    """make(size) gives a cluster. Run the work, with one machine less after each death."""
    # TODO: stage 66: One is lost
    raise NotImplementedError("keep_going")


async def odd_ones(me, flat):
    """The machines whose copy of the weights is not the one that most have."""
    # TODO: stage 67: One counts wrong
    raise NotImplementedError("odd_ones")


def slow_ones(seconds):
    """The machines that need more than 1.5 times as long as the one in the middle."""
    # TODO: stage 68: One is tired
    raise NotImplementedError("slow_ones")


def pause(save, between):
    """The best time between two checkpoints, if saving takes `save`, and a machine
    breaks after `between` on average."""
    # TODO: stage 69: How often to save?
    raise NotImplementedError("pause")
