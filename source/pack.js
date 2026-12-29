// Compacte et protège le code. Lancer après build.py : npm install && node pack.js
const fs=require('fs'),O=require('javascript-obfuscator'),C=require('clean-css'),{minify}=require('html-minifier-terser'),P=__dirname+'/../public/';
(async()=>{
fs.writeFileSync(P+'a/site.js',O.obfuscate(fs.readFileSync(P+'a/site.js','utf8'),{compact:true,stringArray:true,stringArrayEncoding:['base64'],stringArrayThreshold:1,splitStrings:true,splitStringsChunkLength:12,identifierNamesGenerator:'hexadecimal',seed:7}).getObfuscatedCode());
const m=new C({level:1}).minify(fs.readFileSync(P+'a/style.css','utf8'));if(m.warnings.length||m.errors.length)console.log(m.warnings,m.errors);fs.writeFileSync(P+'a/style.css',m.styles);
for(const f of fs.readdirSync(P).filter(x=>x.endsWith('.html')))fs.writeFileSync(P+f,await minify(fs.readFileSync(P+f,'utf8'),{collapseWhitespace:true,conservativeCollapse:true,removeComments:true}))})()
