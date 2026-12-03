/* ae_check.js - dry-run an AE builder script in a fake After Effects and parse every expression it writes.
   node tools/ae_check.js [path/to/builder.jsx]   (default: ae/Build Template Library.jsx)
   Catches JS syntax errors and broken expressions BEFORE the user runs the script. It cannot catch
   AE range limits (slider max 1e6, font max 1296) - those are listed in docs/TROUBLESHOOTING.md. */
const fs=require('fs');
const exprs=[];
function P(name){ // generic proxy
  const target=function(){};
  return new Proxy(target,{
    get(t,k){ if(k==='expression') return t._e||'';
      if(k==='value') return new Proxy([100,100,100],{get(a,q){ if(q in a) return a[q]; return P(String(q)); }, set(){return true}}); if(k==='numKeys') return 2;
      if(k==='width'||k==='height') return 1000; if(k==='numLayers') return 0; if(k==='numItems') return 1;
      if(k===Symbol.toPrimitive) return ()=> 'x'; if(k==='nullLayer'||k==='guideLayer') return false;
      if(k==='name') return t._n||'n'; if(k==='propertyValueType') return 1; if(k==='expressionEnabled') return false;
      if(k==='file') return null; if(k==='project') return proj;
      if(k==='sourceRectAtTime') return ()=>({left:0,top:-50,width:200,height:100});
      return P(String(k)); },
    set(t,k,v){ if(k==='expression'){ exprs.push(v); t._e=v;} if(k==='name') t._n=v; return true; },
    apply(){ return P(name+'()'); },
    construct(){ return P('new'); }
  });
}
const proj=P('project');
global.app={project:proj,beginUndoGroup(){},endUndoGroup(){},newProject(){},open(){}};
global.Folder=Object.assign(function(){return P('folder')},{});
global.confirm=()=>true; global.$={fileName:'builder.jsx',evalFile:()=>P('manifest')}; global.alert=(m)=>console.log('ALERT',m);
global.File=Object.assign(function(){return P('file')},{saveDialog:()=>null});
global.PropertyValueType={TwoD_SPATIAL:6,ThreeD_SPATIAL:7};
global.ParagraphJustification={CENTER_JUSTIFY:1,LEFT_JUSTIFY:2,RIGHT_JUSTIFY:3};
global.BlendingMode={SCREEN:1,MULTIPLY:2}; global.KeyframeEase=function(){};
global.CompItem=function(){};global.FolderItem=function(){};global.CameraLayer=function(){};global.LightLayer=function(){};
global.ImportOptions=function(){}; global.Shape=function(){}; global.MarkerValue=function(c){this.comment=c};
const path=require('path');
const target=process.argv[2]||path.join(__dirname,'..','ae','Build Template Library.jsx');
let main=fs.readFileSync(target,'utf8');
let lib='';
main=main.replace(/^#include\s+"(.+)"\s*$/m,(m,inc)=>{let f=path.join(path.dirname(target),inc);if(!fs.existsSync(f))f=path.join(__dirname,'..','ae',inc);lib=fs.readFileSync(f,'utf8');return '';});
(0,eval)(lib+main);
let bad=0;
exprs.forEach((e,i)=>{ try{ new Function('thisComp','comp','text','time','effect','content','value','ease','wiggle', e);}catch(err){bad++;console.log('BAD EXPR',err.message,'\n',e,'\n')} });
console.log('expressions written:',exprs.length,'syntax errors:',bad);
