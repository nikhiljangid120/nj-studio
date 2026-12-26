import {build} from "esbuild";
import {writeFileSync} from "node:fs";
import {resolve} from "node:path";
await build({entryPoints:["desk.jsx"],bundle:true,minify:true,jsx:"automatic",outfile:"out/desk.js",
 nodePaths:[resolve("node_modules")],tsconfigRaw:{compilerOptions:{}},loader:{".woff2":"dataurl",".woff":"dataurl"},
 define:{"process.env.NODE_ENV":'"production"'}});
writeFileSync("out/desk.html",`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NJ Studio / Cut desk</title><link rel="stylesheet" href="desk.css"><div id="root"></div><script src="desk.js"></script></html>`);
console.log("Open out/desk.html");
