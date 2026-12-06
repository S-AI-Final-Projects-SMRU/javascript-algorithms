const fs = require('fs');
const path = require('path');
const Module = require('module');
const babel = require('@babel/core');

const repoRoot = path.resolve(__dirname, '../..');
const srcPrefix = path.join(repoRoot, 'src') + path.sep;

// Compile ES modules under src/ on the fly using the repository's .babelrc.
const originalJsLoader = Module._extensions['.js'];
Module._extensions['.js'] = function compileSrcEsm(mod, filename) {
  if (filename.startsWith(srcPrefix)) {
    const source = fs.readFileSync(filename, 'utf8');
    const transformed = babel.transformSync(source, {
      filename,
      presets: ['@babel/preset-env'],
    });
    return mod._compile(transformed.code, filename);
  }
  return originalJsLoader(mod, filename);
};

const Graph = require(path.join(repoRoot, 'src/data-structures/graph/Graph')).default;
const GraphVertex = require(path.join(repoRoot, 'src/data-structures/graph/GraphVertex')).default;
const GraphEdge = require(path.join(repoRoot, 'src/data-structures/graph/GraphEdge')).default;
const eulerianPath = require(path.join(repoRoot, 'src/algorithms/graph/eulerian-path/eulerianPath')).default;

function buildGraph(inputs) {
  const verticesMap = {};
  inputs.vertices.forEach((key) => {
    verticesMap[key] = new GraphVertex(key);
  });

  const graph = new Graph();
  inputs.vertices.forEach((key) => {
    graph.addVertex(verticesMap[key]);
  });

  inputs.edges.forEach(([startKey, endKey]) => {
    const startVertex = verticesMap[startKey];
    const endVertex = verticesMap[endKey];
    graph.addEdge(new GraphEdge(startVertex, endVertex));
  });

  return { graph, verticesMap };
}

function runReturnCheck(inputs) {
  const { graph } = buildGraph(inputs);
  try {
    const result = eulerianPath(graph);
    return {
      threw: false,
      error: null,
      vertex_keys: result.map((vertex) => vertex.getKey()),
    };
  } catch (err) {
    return {
      threw: true,
      error: err.message,
      vertex_keys: null,
    };
  }
}

function runMutationCheck(inputs) {
  const { graph, verticesMap } = buildGraph(inputs);
  try {
    eulerianPath(graph);
  } catch (err) {
    // Expected for invalid boundary fixtures; still inspect post-call graph state.
  }

  const degreesAfter = {};
  Object.keys(verticesMap).forEach((key) => {
    degreesAfter[key] = verticesMap[key].getDegree();
  });

  return {
    edges_after: graph.getAllEdges().map((edge) => edge.getKey()),
    vertices_after: graph.getAllVertices().map((vertex) => vertex.getKey()),
    degrees_after: degreesAfter,
  };
}

const fixturesPath = process.argv[2];
const fixturesDoc = JSON.parse(fs.readFileSync(fixturesPath, 'utf8'));

const observations = fixturesDoc.fixtures.map((fixture) => ({
  id: fixture.id,
  actual_return: runReturnCheck(fixture.inputs),
  actual_mutation: runMutationCheck(fixture.inputs),
}));

process.stdout.write(`${JSON.stringify({ observations }, null, 2)}\n`);
