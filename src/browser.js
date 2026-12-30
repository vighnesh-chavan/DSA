/* Finds a Chromium for the browser checks. Override with CHROMIUM=/path/to/binary. */
const fs=require('fs'),os=require('os'),path=require('path');
function find(){
 if(process.env.CHROMIUM)return process.env.CHROMIUM;
 for(const root of [os.homedir()+'/Library/Caches/ms-playwright',os.homedir()+'/.cache/ms-playwright'])if(fs.existsSync(root))for(const d of fs.readdirSync(root).filter(x=>x.startsWith('chromium_headless_shell')).sort().reverse())for(const s of fs.readdirSync(path.join(root,d))){const f=path.join(root,d,s,'chrome-headless-shell');if(fs.existsSync(f))return f}
 for(const f of ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium','/usr/bin/google-chrome'])if(fs.existsSync(f))return f;
}
exports.launch=()=>require('playwright-core').chromium.launch({executablePath:find()});
