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

const hammingDistance = require(
  path.join(repoRoot, 'src/algorithms/string/hamming-distance/hammingDistance'),
).default;

function runFixture(inputs) {
  const { a, b } = inputs;
  let actualReturn;
  try {
    const distance = hammingDistance(a, b);
    actualReturn = {
      threw: false,
      error: null,
      distance,
    };
  } catch (err) {
    actualReturn = {
      threw: true,
      error: err.message,
      distance: null,
    };
  }

  return {
    actual_return: actualReturn,
    actual_mutation: {
      a_after: a,
      b_after: b,
    },
  };
}

const fixturesPath = process.argv[2];
const fixturesDoc = JSON.parse(fs.readFileSync(fixturesPath, 'utf8'));

const observations = fixturesDoc.fixtures.map((fixture) => ({
  id: fixture.id,
  ...runFixture(fixture.inputs),
}));

process.stdout.write(`${JSON.stringify({ observations }, null, 2)}\n`);
