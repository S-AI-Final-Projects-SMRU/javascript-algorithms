# R51-T008 Source Analysis (`kruskal.js`)

## Target
- **File**: `src/algorithms/graph/kruskal/kruskal.js`
- **Exported Function**: `export default function kruskal(graph)` (`kruskal.js:9`)

## Public Interface & Return Structure
- **Input**: `graph` (`Graph` instance, undirected).
- **Return**: `minimumSpanningTree` (`Graph` instance at `kruskal.js:17, 61`), containing all vertices connected by the selected MST edges (`minimumSpanningTree.addEdge(currentEdge)` at `kruskal.js:57`).

## External Dependencies (`kruskal.js:1-3`)
1. `Graph` (`src/data-structures/graph/Graph.js`)
2. `QuickSort` (`src/algorithms/sorting/quick-sort/QuickSort.js`)
3. `DisjointSet` (`src/data-structures/disjoint-set/DisjointSet.js`)

## Input Preconditions & Failure Branch (Exact Source Lines)
1. **Undirected graph precondition / failure branch** (`kruskal.js:12-14`):
   - `if (graph.isDirected)` throws `new Error("Kruskal's algorithms works only for undirected graphs")`.
   - Because this check runs first, directed inputs fail immediately without mutating `graph`.
2. **Edge sorting** (`kruskal.js:20-33`):
   - `new QuickSort(sortingCallbacks).sort(graph.getAllEdges())` sorts all edges in non-decreasing weight order (`compareCallback` at `kruskal.js:25-31`).
3. **Disjoint-set initialization** (`kruskal.js:36-41`):
   - `graph.getAllVertices().forEach((graphVertex) => disjointSet.makeSet(graphVertex))` creates one set per vertex keyed by `graphVertex.getKey()`.
4. **Cycle-free edge selection** (`kruskal.js:47-59`):
   - Iterates `sortedEdges` and adds `currentEdge` to `minimumSpanningTree` only when `!disjointSet.inSameSet(currentEdge.startVertex, currentEdge.endVertex)` (`kruskal.js:52`), then unions the two sets (`kruskal.js:54`).

## Mutation Behavior
- `kruskal` does not mutate `graph.isDirected`, `graph.vertices`, `graph.edges`, `graph.getWeight()`, or `graph.toString()`.
- When `graph.isDirected` is `true`, `kruskal` throws at `kruskal.js:13` before constructing `minimumSpanningTree`, leaving all caller state untouched.
