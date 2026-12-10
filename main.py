#!/usr/bin/env python3
"""2-SAT solver for the make.fun 64-Instance 2-SAT Sprint.

Reads every ``<id>.in`` in the input directory and writes ``<id>.out``
with one line per instance, ``SAT`` or ``UNSAT``.

Method: the classic linear-time reduction to strong connectivity. Each
variable owns two nodes, one for the literal and one for its negation;
each clause ``(a OR b)`` becomes the two implications ``(not a -> b)``
and ``(not b -> a)``. The formula is satisfiable exactly when no
variable shares a strongly connected component with its own negation.
Components come from Tarjan's algorithm in a single iterative pass --
one walk, no reversed graph, no recursion -- so the running time stays
linear in the size of the implication graph and the constant stays
small, which matters because the grade ranks equal scores by time.

Deterministic: the same input bytes always produce the same output
bytes. No clock, no randomness, nothing read from the environment
except the two directory variables below. The only imports are ``os``
(for the directories) and nothing else, so startup stays short --
the grade also ranks equal scores by wall time.
"""

import os

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def literal_node(literal):
    """Node of a literal. Variable ``v`` (1-based) lives on nodes
    ``2*(v-1)`` (``v`` true) and ``2*(v-1)+1`` (``v`` false), so a node
    and its negation differ only in the lowest bit. Used by the
    docstring-level description; the hot loop below inlines the same
    arithmetic to avoid a call per literal."""
    if literal > 0:
        return 2 * (literal - 1)
    return 2 * (-literal - 1) + 1


def tarjan_components(graph, nodes):
    """Component id of every node, from Tarjan's algorithm in one
    iterative pass. Each stack frame is ``[node, next_child]``, so a
    node resumes exactly where it left off after each child returns;
    when a frame finishes, its lowlink is handed to its parent, and a
    node whose lowlink equals its own index is the root of a finished
    component, popped off the search stack in one go. Nodes sharing
    an id are mutually reachable."""
    index = [-1] * nodes
    low = [0] * nodes
    on_stack = bytearray(nodes)
    comp = [-1] * nodes
    counter = 0
    ncomp = 0
    search = []
    for start in range(nodes):
        if index[start] >= 0:
            continue
        index[start] = low[start] = counter
        counter += 1
        search.append(start)
        on_stack[start] = 1
        frames = [[start, 0]]
        while frames:
            frame = frames[-1]
            node = frame[0]
            idx = frame[1]
            nbrs = graph[node]
            if idx < len(nbrs):
                frame[1] = idx + 1
                nxt = nbrs[idx]
                if index[nxt] < 0:
                    index[nxt] = low[nxt] = counter
                    counter += 1
                    search.append(nxt)
                    on_stack[nxt] = 1
                    frames.append([nxt, 0])
                elif on_stack[nxt]:
                    if index[nxt] < low[node]:
                        low[node] = index[nxt]
            else:
                frames.pop()
                if frames:
                    parent = frames[-1][0]
                    if low[node] < low[parent]:
                        low[parent] = low[node]
                if low[node] == index[node]:
                    while True:
                        member = search.pop()
                        on_stack[member] = 0
                        comp[member] = ncomp
                        if member == node:
                            break
                    ncomp += 1
    return comp


def solve_cases(numbers):
    """Solve every instance in one flat list of parsed integers.

    Layout: ``T`` first, then per instance ``N M`` followed by ``M``
    pairs of literals. Returns the list of ``SAT`` / ``UNSAT`` lines.
    """
    if not numbers:
        return []
    pos = 0
    total = numbers[0]
    pos += 1
    answers = []
    for _ in range(total):
        n_vars = numbers[pos]
        n_clauses = numbers[pos + 1]
        pos += 2
        nodes = 2 * n_vars
        graph = [[] for _ in range(nodes)]
        for _ in range(n_clauses):
            a = numbers[pos]
            b = numbers[pos + 1]
            pos += 2
            # Node of a literal, inlined (see literal_node): 2*(v-1) for
            # a positive literal, 2*(v-1)+1 for a negative one; the
            # negation of a node is the node with its lowest bit flipped.
            pa = 2 * (a - 1) if a > 0 else 2 * (-a - 1) + 1
            pb = 2 * (b - 1) if b > 0 else 2 * (-b - 1) + 1
            graph[pa ^ 1].append(pb)
            graph[pb ^ 1].append(pa)
        comp = tarjan_components(graph, nodes)
        sat = True
        for var in range(n_vars):
            if comp[2 * var] == comp[2 * var + 1]:
                sat = False
                break
        answers.append("SAT" if sat else "UNSAT")
    return answers


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    names = sorted(name for name in os.listdir(INPUT_DIR)
                   if name.endswith(".in"))
    for name in names:
        with open(os.path.join(INPUT_DIR, name), "rb") as handle:
            numbers = list(map(int, handle.read().split()))
        answers = solve_cases(numbers)
        out_name = name[:-3] + ".out"
        with open(os.path.join(OUTPUT_DIR, out_name), "w",
                  encoding="ascii") as handle:
            handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
