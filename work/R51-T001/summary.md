# R51-T001 Verification Summary (`eulerianPath`)

- Target: `src/algorithms/graph/eulerian-path/eulerianPath.js` (`eulerianPath` at line `9`)
- Overall Status: **PASS**
- Focused Jest Command: `npx jest src/algorithms/graph/eulerian-path/__test__/eulerianPath.test.js --watchAll=false` (passed: 11/11)
- Native Repo Test Command: `npm test -- --watchAll=false` (passed: 595/595)
- Lint Command: `npm run lint` (exit code: 0)

## Tool Versions

- `node`: `v26.9.0`
- `npm`: `11.19.1`
- `jest`: `30.1.3`
- `eslint`: `v8.57.1`
- `python3`: `Python 3.14.7`
- `git_head`: `85293e3`

## Fixture Checks (Return Values vs Observable Mutations)

### `smallest_valid` (smallest supported input) — PASS
- Inputs: `{"vertices": ["A", "B"], "edges": [["A", "B"]]}`
- Preconditions:
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:20-22`: graph.getAllEdges() collects initial unvisited edge A_B
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:26-28`: graph.getAllVertices() and vertex.getDegree() % 2 classify A (deg 1) and B (deg 1) into oddRankVertices
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:38-42`: oddRankVertices has length 2 so isCircuit is false and the precondition check passes without throwing
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:54-55`: startVertex is selected as the first key in oddRankVertices ('A')
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:73-75`: Single incident edge is selected without bridge filtering when currentEdges.length === 1
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:97`: Traversed edge is deleted in-place from graph via graph.deleteEdge(edgeToDelete)
- Return Expected: `{"threw": false, "error": null, "vertex_keys": ["A", "B"]}`
- Return Actual:   `{"threw": false, "error": null, "vertex_keys": ["A", "B"]}` (match=True)
- Mutation Expected: `{"edges_after": [], "vertices_after": ["A", "B"], "degrees_after": {"A": 0, "B": 0}}`
- Mutation Actual:   `{"edges_after": [], "vertices_after": ["A", "B"], "degrees_after": {"A": 0, "B": 0}}` (match=True)

### `empty_graph_boundary` (domain boundary (empty graph)) — PASS
- Inputs: `{"vertices": [], "edges": []}`
- Preconditions:
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:19-22`: graph.getAllEdges() returns empty array leaving notVisitedEdges empty
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:38-42`: oddRankVertices has length 0 so isCircuit is true and validation passes
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:60,100`: while loop terminates immediately when notVisitedEdges is empty and returns []
- Return Expected: `{"threw": false, "error": null, "vertex_keys": []}`
- Return Actual:   `{"threw": false, "error": null, "vertex_keys": []}` (match=True)
- Mutation Expected: `{"edges_after": [], "vertices_after": [], "degrees_after": {}}`
- Mutation Actual:   `{"edges_after": [], "vertices_after": [], "degrees_after": {}}` (match=True)

### `ordinary_semi_eulerian_with_bridge` (ordinary input) — PASS
- Inputs: `{"vertices": ["A", "B", "C", "D"], "edges": [["A", "B"], ["B", "C"], ["C", "A"], ["C", "D"]]}`
- Preconditions:
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:26-32`: vertex.getDegree() % 2 partitions A(2), B(2) as evenRankVertices and C(3), D(1) as oddRankVertices
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:38-42`: isCircuit is false and oddRankVertices length is 2
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:54-55`: startVertex picks first odd-ranked vertex ('C')
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:67,78`: graphBridges(graph) detects bridge C_D so currentEdges.filter excludes it while non-bridge edges exist
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:97`: All 4 traversed edges are deleted in-place from graph
- Return Expected: `{"threw": false, "error": null, "vertex_keys": ["C", "B", "A", "C", "D"]}`
- Return Actual:   `{"threw": false, "error": null, "vertex_keys": ["C", "B", "A", "C", "D"]}` (match=True)
- Mutation Expected: `{"edges_after": [], "vertices_after": ["A", "B", "C", "D"], "degrees_after": {"A": 0, "B": 0, "C": 0, "D": 0}}`
- Mutation Actual:   `{"edges_after": [], "vertices_after": ["A", "B", "C", "D"], "degrees_after": {"A": 0, "B": 0, "C": 0, "D": 0}}` (match=True)

### `repeated_parallel_edges` (repeated-value / parallel-edge domain boundary) — PASS
- Inputs: `{"vertices": ["A", "B"], "edges": [["A", "B"], ["B", "A"]]}`
- Preconditions:
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:26-32`: Both vertices have degree 2 (even), placing both in evenRankVertices and leaving oddRankVertices empty
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:38`: isCircuit is true because oddRankVertices is empty
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:47-51`: startVertex picks first even-ranked vertex ('A')
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:67,73-78`: graphBridges(graph) marks A_B; filter(!bridges[edge.getKey()]) picks parallel edge B_A first, then sole remaining A_B
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:97`: Both parallel edges are deleted from graph via graph.deleteEdge
- Return Expected: `{"threw": false, "error": null, "vertex_keys": ["A", "B", "A"]}`
- Return Actual:   `{"threw": false, "error": null, "vertex_keys": ["A", "B", "A"]}` (match=True)
- Mutation Expected: `{"edges_after": [], "vertices_after": ["A", "B"], "degrees_after": {"A": 0, "B": 0}}`
- Mutation Actual:   `{"edges_after": [], "vertices_after": ["A", "B"], "degrees_after": {"A": 0, "B": 0}}` (match=True)

### `invalid_odd_rank_count_boundary` (precondition error boundary) — PASS
- Inputs: `{"vertices": ["A", "B", "C", "D", "E"], "edges": [["A", "B"], ["A", "C"], ["A", "D"], ["A", "E"]]}`
- Preconditions:
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:26-28`: oddRankVertices contains 4 vertices (B, C, D, E) each with degree 1
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:40-41`: !isCircuit && Object.values(oddRankVertices).length !== 2 triggers Error throw before traversal loop
  - `src/algorithms/graph/eulerian-path/eulerianPath.js:60,97`: graph.deleteEdge is never reached so input graph edges remain unmutated
- Return Expected: `{"threw": true, "error": "Eulerian path must contain two odd-ranked vertices", "vertex_keys": null}`
- Return Actual:   `{"threw": true, "error": "Eulerian path must contain two odd-ranked vertices", "vertex_keys": null}` (match=True)
- Mutation Expected: `{"edges_after": ["A_B", "A_C", "A_D", "A_E"], "vertices_after": ["A", "B", "C", "D", "E"], "degrees_after": {"A": 4, "B": 1, "C": 1, "D": 1, "E": 1}}`
- Mutation Actual:   `{"edges_after": ["A_B", "A_C", "A_D", "A_E"], "vertices_after": ["A", "B", "C", "D", "E"], "degrees_after": {"A": 4, "B": 1, "C": 1, "D": 1, "E": 1}}` (match=True)
