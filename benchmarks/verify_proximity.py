"""Compare pinned git revisions. Run python -m benchmarks.verify_proximity."""
import gc
import json
import platform
import random
import subprocess
from importlib.metadata import version
from time import perf_counter_ns

import networkx as nx
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from threadpoolctl import threadpool_limits

OLD = "a20b018300da57a26578f8e7442b890193950afa"
NEW = "ed8c5e09b0faec539b5a01cd51667c2e6fa32bde"
ROUNDS = 40


def source(rev):
    return subprocess.check_output(
        ["git", "show", f"{rev}:coscientist/proximity_agent.py"], text=True
    )


def variants():
    old, new = source(OLD), source(NEW)
    # Exchange just the insertion loop, keeping the other revision's cosine path.
    def swap_loop(base, donor):
        start = "        for i, id_x in enumerate(hypothesis_ids_x):"
        end = "    def update_edges("
        loop = donor[donor.index(start):donor.index(end)]
        if "start = i + 1" in loop:
            loop = "        same_batch = hypothesis_ids_x is hypothesis_ids_y\n" + loop
        return base[:base.index(start)] + loop + base[base.index(end):]

    codes = dict(old=old, new=new, loop_only=swap_loop(old, new),
                 cosine_only=swap_loop(new, old))
    classes = {}
    for name, code in codes.items():
        namespace = {"__name__": name}
        exec(compile(code, name, "exec"), namespace)
        classes[name] = namespace["ProximityGraph"]
    return classes


def prepare(cls, vectors, existing):
    obj = cls()
    for i, v in enumerate(vectors):
        if i == existing and existing:
            obj.update_edges()
        obj.graph.add_node(i, embedding=v)
    return obj


def verify(cls, vectors, existing):
    obj = prepare(cls, vectors, existing)
    writes = 0
    insert = obj.graph.add_edge

    def counted(*args, **kwargs):
        nonlocal writes
        writes += 1
        return insert(*args, **kwargs)

    obj.graph.add_edge = counted
    obj.update_edges()
    n = len(vectors)
    assert obj.graph.number_of_edges() == n * (n - 1) // 2
    expected = cosine_similarity(vectors)
    np.fill_diagonal(expected, 0)
    np.testing.assert_allclose(nx.to_numpy_array(obj.graph), expected, atol=1e-12, rtol=0)
    obj.update_edges()
    assert obj.graph.number_of_edges() == n * (n - 1) // 2
    return writes


def measure(classes, existing, added):
    vectors = np.random.default_rng(42).normal(size=(existing + added, 256))
    writes = {k: verify(cls, vectors, existing) for k, cls in classes.items()}
    samples = {k: [] for k in classes}
    rng = random.Random(42)
    names = list(classes)
    orders = []
    for _ in range(ROUNDS // len(names)):
        rng.shuffle(names)
        orders.extend(names[i:] + names[:i] for i in range(len(names)))
    rng.shuffle(orders)
    for order in orders:
        gc.collect()
        gc.disable()
        try:
            for name in order:
                obj = prepare(classes[name], vectors, existing)
                start = perf_counter_ns()
                obj.update_edges()
                elapsed = perf_counter_ns() - start
                samples[name].append(elapsed)
        finally:
            gc.enable()
    relative = 100 * (1 - np.array(samples["new"]) / np.array(samples["old"]))
    draws = np.random.default_rng(42).choice(relative, size=(10000, ROUNDS))
    interval = np.percentile(np.median(draws, axis=1), [2.5, 97.5])
    return dict(existing=existing, added=added, writes=writes,
                median_ms={k: np.median(v) / 1e6 for k, v in samples.items()},
                reduction_percent=float(np.median(relative)), ci95=interval.tolist(),
                faster_pairs=int((relative > 0).sum()), orders=orders, samples_ns=samples)


def main():
    classes = variants()
    pair = {k: classes[k] for k in ("old", "new")}
    with threadpool_limits(limits=1):
        results = [measure(pair, 0, 4), measure(pair, 24, 2), measure(pair, 0, 24),
                   measure(pair, 0, 128), measure(classes, 0, 256)]
    print(json.dumps(dict(old=OLD, new=NEW, platform=platform.platform(),
                          python=platform.python_version(),
                          packages={k: version(k) for k in
                                    ("numpy", "networkx", "scikit-learn", "threadpoolctl")},
                          results=results)))


if __name__ == "__main__":
    main()
