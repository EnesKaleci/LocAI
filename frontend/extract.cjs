const Word = require("word-extractor")
new Word().extract(require("node:fs").readFileSync(0))
 .then(doc=>process.stdout.write(JSON.stringify([doc.getBody()])))
 .catch(()=>process.exitCode=1)
