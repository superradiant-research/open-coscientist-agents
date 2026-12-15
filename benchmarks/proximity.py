"""Run with python -m benchmarks.proximity from the repository root."""
import statistics
import time

import numpy as np

from coscientist.proximity_agent import ProximityGraph


def benchmark():
    vectors = np.random.default_rng(42).normal(size=(256, 256))
    samples = []
    for _ in range(11):
        graph = ProximityGraph()
        for i, v in enumerate(vectors):
            graph.graph.add_node(i, embedding=v)
        start = time.perf_counter()
        graph.update_edges()
        samples.append((time.perf_counter() - start) * 1000)
        assert graph.graph.number_of_edges() == 32640
    print(f"Median of 10 runs after warmup: {statistics.median(samples[1:]):.2f} ms")


if __name__ == "__main__":
    benchmark()
