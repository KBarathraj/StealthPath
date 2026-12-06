"""S5 warm start: the production tabular Q-learner, transcribed with one addition.

`stealthpath.planners.q_learning.train` cannot start from an existing table, so
the training loop is copied here line for line and given `q_init`. Nothing else
changes: same RNG draws in the same order, same TD update, same dead-end and
hop-cap penalties, same tie-break. Checkpointing is omitted because it calls
`greedy_path` only (no RNG, no Q writes), so it cannot affect the learned table;
`test_warm_q_matches_production_from_empty_table` proves the copy reproduces
production byte for byte when `q_init` is None.

Exploration for C4-W is set through the existing `QLearningConfig` fields
(`epsilon_start`, `episodes`), which the production schedule already reads.
"""
from __future__ import annotations

import random

from stealthpath.ad_schema import category_of
from stealthpath.planners.exact_history import category_representatives
from stealthpath.planners.q_learning import (
    QLearningConfig, _epsilon, _mask_bits, greedy_path)


def train_q(graph, source, targets, cost, cfg: QLearningConfig, allowed,
            q_init: dict | None = None):
    """Returns (q, final_path_or_None, goal_reached_total)."""
    allowed = set(allowed)
    target_set = set(targets)
    bits = _mask_bits(allowed)
    reps = category_representatives(graph, allowed)
    rng = random.Random(cfg.seed)

    actions: dict[int, list[int]] = {}
    for n in range(len(graph.nodes)):
        actions[n] = [ei for ei in graph.out_edge_indices(n)
                      if graph.edges[ei].rel_type in allowed]

    def history_for(mask):
        return tuple(reps[c] for c, b in sorted(bits.items()) if mask & b and c in reps)

    q: dict = dict(q_init) if q_init else {}

    def qval(node, mask, ei):
        return q.get((node, mask, ei), 0.0)

    def best_value(node, mask):
        acts = actions[node]
        if not acts:
            return 0.0
        return max(qval(node, mask, ei) for ei in acts)

    goal_reached = 0
    for ep in range(cfg.episodes):
        node, mask = source, 0
        eps = _epsilon(cfg, ep)
        reached = False
        for _ in range(cfg.max_hops):
            acts = actions[node]
            if not acts:
                break
            if rng.random() < eps:
                ei = acts[rng.randrange(len(acts))]
            else:
                best = max(qval(node, mask, a) for a in acts)
                ei = next(a for a in acts if qval(node, mask, a) == best)
            step = cost(graph, ei, history_for(mask))
            edge = graph.edges[ei]
            nxt_node = edge.target
            nxt_mask = mask | bits[category_of(edge.rel_type)]
            reward = -step
            dead_end = False
            if nxt_node in target_set:
                target_q = 0.0
                reached = True
            elif not actions[nxt_node]:
                target_q = cfg.failure_penalty
                dead_end = True
            else:
                target_q = best_value(nxt_node, nxt_mask)
            key = (node, mask, ei)
            old = q.get(key, 0.0)
            q[key] = old + cfg.alpha * (reward + cfg.gamma * target_q - old)
            node, mask = nxt_node, nxt_mask
            if reached or dead_end:
                break
        if reached:
            goal_reached += 1
        else:
            acts = actions[node]
            if acts:
                best = max(qval(node, mask, a) for a in acts)
                ei = next(a for a in acts if qval(node, mask, a) == best)
                key = (node, mask, ei)
                old = q.get(key, 0.0)
                q[key] = old + cfg.alpha * (cfg.failure_penalty - old)

    final = greedy_path(graph, source, target_set, cost, q, bits, reps,
                        actions, cfg.max_hops)
    return q, final, goal_reached


def replay_context(graph, allowed):
    """Per-configuration preprocessing for replay (charged like S2's heuristic):
    category bits, representatives and the walkable action lists."""
    allowed = set(allowed)
    actions = {n: [ei for ei in graph.out_edge_indices(n)
                   if graph.edges[ei].rel_type in allowed]
               for n in range(len(graph.nodes))}
    return _mask_bits(allowed), category_representatives(graph, allowed), actions


def replay(graph, source, targets, cost, q, ctx, max_hops=20):
    """Greedy walk of an existing table on a (possibly changed) graph."""
    bits, reps, actions = ctx
    return greedy_path(graph, source, set(targets), cost, q, bits, reps,
                       actions, max_hops)
