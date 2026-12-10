import GraphVertex from '../../../../data-structures/graph/GraphVertex';
import GraphEdge from '../../../../data-structures/graph/GraphEdge';
import Graph from '../../../../data-structures/graph/Graph';
import kruskal from '../kruskal';

describe('kruskal', () => {
  it('should fire an error for directed graph', () => {
    function applyPrimToDirectedGraph() {
      const graph = new Graph(true);

      kruskal(graph);
    }

    expect(applyPrimToDirectedGraph).toThrow();
  });

  it('should find minimum spanning tree', () => {
    const vertexA = new GraphVertex('A');
    const vertexB = new GraphVertex('B');
    const vertexC = new GraphVertex('C');
    const vertexD = new GraphVertex('D');
    const vertexE = new GraphVertex('E');
    const vertexF = new GraphVertex('F');
    const vertexG = new GraphVertex('G');

    const edgeAB = new GraphEdge(vertexA, vertexB, 2);
    const edgeAD = new GraphEdge(vertexA, vertexD, 3);
    const edgeAC = new GraphEdge(vertexA, vertexC, 3);
    const edgeBC = new GraphEdge(vertexB, vertexC, 4);
    const edgeBE = new GraphEdge(vertexB, vertexE, 3);
    const edgeDF = new GraphEdge(vertexD, vertexF, 7);
    const edgeEC = new GraphEdge(vertexE, vertexC, 1);
    const edgeEF = new GraphEdge(vertexE, vertexF, 8);
    const edgeFG = new GraphEdge(vertexF, vertexG, 9);
    const edgeFC = new GraphEdge(vertexF, vertexC, 6);

    const graph = new Graph();

    graph
      .addEdge(edgeAB)
      .addEdge(edgeAD)
      .addEdge(edgeAC)
      .addEdge(edgeBC)
      .addEdge(edgeBE)
      .addEdge(edgeDF)
      .addEdge(edgeEC)
      .addEdge(edgeEF)
      .addEdge(edgeFC)
      .addEdge(edgeFG);

    expect(graph.getWeight()).toEqual(46);

    const minimumSpanningTree = kruskal(graph);

    expect(minimumSpanningTree.getWeight()).toBe(24);
    expect(minimumSpanningTree.getAllVertices().length).toBe(graph.getAllVertices().length);
    expect(minimumSpanningTree.getAllEdges().length).toBe(graph.getAllVertices().length - 1);
    expect(minimumSpanningTree.toString()).toBe('E,C,A,B,D,F,G');
  });

  it('should find minimum spanning tree for simple graph', () => {
    const vertexA = new GraphVertex('A');
    const vertexB = new GraphVertex('B');
    const vertexC = new GraphVertex('C');
    const vertexD = new GraphVertex('D');

    const edgeAB = new GraphEdge(vertexA, vertexB, 1);
    const edgeAD = new GraphEdge(vertexA, vertexD, 3);
    const edgeBC = new GraphEdge(vertexB, vertexC, 1);
    const edgeBD = new GraphEdge(vertexB, vertexD, 3);
    const edgeCD = new GraphEdge(vertexC, vertexD, 1);

    const graph = new Graph();

    graph
      .addEdge(edgeAB)
      .addEdge(edgeAD)
      .addEdge(edgeBC)
      .addEdge(edgeBD)
      .addEdge(edgeCD);

    expect(graph.getWeight()).toEqual(9);

    const minimumSpanningTree = kruskal(graph);

    expect(minimumSpanningTree.getWeight()).toBe(3);
    expect(minimumSpanningTree.getAllVertices().length).toBe(graph.getAllVertices().length);
    expect(minimumSpanningTree.getAllEdges().length).toBe(graph.getAllVertices().length - 1);
    expect(minimumSpanningTree.toString()).toBe('A,B,C,D');
  });

  it('should satisfy R51-T008 regression cases, failure branch, and state preservation', () => {
    // Precondition & branch source-line references:
    // - Undirected precondition / directed error branch: kruskal.js:12-14
    // - Edge sorting by weight: kruskal.js:20-33
    // - DisjointSet vertex initialization: kruskal.js:36-41
    // - Cycle-skipping MST construction: kruskal.js:47-59

    // 1. Smallest valid input: 2 vertices (A, B) with 1 edge A_B (weight 1).
    const smallA = new GraphVertex('A');
    const smallB = new GraphVertex('B');
    const smallGraph = new Graph();
    smallGraph.addEdge(new GraphEdge(smallA, smallB, 1));

    const smallMst = kruskal(smallGraph);
    expect(smallMst.getWeight()).toBe(1);
    expect(smallMst.getAllVertices().map((v) => v.getKey())).toEqual(['A', 'B']);
    expect(smallMst.getAllEdges().map((e) => e.getKey())).toEqual(['A_B']);
    expect(smallMst.toString()).toBe('A,B');
    expect(smallGraph.getWeight()).toBe(1);
    expect(smallGraph.getAllEdges().map((e) => e.getKey())).toEqual(['A_B']);

    // 2. Empty undirected graph boundary (kruskal.js:17, 47, 61).
    const emptyGraph = new Graph();
    const emptyMst = kruskal(emptyGraph);
    expect(emptyMst.getWeight()).toBe(0);
    expect(emptyMst.getAllVertices()).toEqual([]);
    expect(emptyMst.getAllEdges()).toEqual([]);

    // 3. Failure branch: directed graph throws (kruskal.js:12-14) and preserves caller state.
    const dirA = new GraphVertex('A');
    const dirB = new GraphVertex('B');
    const directedGraph = new Graph(true);
    directedGraph.addEdge(new GraphEdge(dirA, dirB, 5));

    expect(() => kruskal(directedGraph)).toThrow(
      'Kruskal\'s algorithms works only for undirected graphs',
    );
    expect(directedGraph.isDirected).toBe(true);
    expect(directedGraph.getWeight()).toBe(5);
    expect(directedGraph.getAllVertices().map((v) => v.getKey())).toEqual(['A', 'B']);
    expect(directedGraph.getAllEdges().map((e) => e.getKey())).toEqual(['A_B']);

    // 4. Ordinary graph call immediately after the failure branch.
    const ordA = new GraphVertex('A');
    const ordB = new GraphVertex('B');
    const ordC = new GraphVertex('C');
    const ordD = new GraphVertex('D');
    const ordinaryGraph = new Graph();
    ordinaryGraph
      .addEdge(new GraphEdge(ordA, ordB, 1))
      .addEdge(new GraphEdge(ordB, ordC, 2))
      .addEdge(new GraphEdge(ordA, ordC, 4))
      .addEdge(new GraphEdge(ordC, ordD, 3));

    const ordinaryMst = kruskal(ordinaryGraph);
    expect(ordinaryMst.getWeight()).toBe(6);
    expect(ordinaryMst.getAllVertices().map((v) => v.getKey())).toEqual(['A', 'B', 'C', 'D']);
    expect(ordinaryMst.getAllEdges().map((e) => e.getKey())).toEqual(['A_B', 'B_C', 'C_D']);
    expect(ordinaryMst.toString()).toBe('A,B,C,D');
    expect(ordinaryGraph.getWeight()).toBe(10);
    expect(ordinaryGraph.getAllEdges().map((e) => e.getKey())).toEqual([
      'A_B',
      'B_C',
      'A_C',
      'C_D',
    ]);
  });
});
