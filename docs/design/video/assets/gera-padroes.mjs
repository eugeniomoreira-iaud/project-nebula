import {load} from 'CAMINHO/lina-design-system/ferramentas/_carregar.mjs';import fs from 'fs';
const {LinaTexture}=load();
for(const [n,bg,l] of [['cr','#FAF5C6','#EFE8B2'],['tf','#2F6A62','#285B54'],['tt','#14322E','#1C413C']])fs.writeFileSync(`../t2/pad_${n}.svg`,`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><rect width="1080" height="1920" fill="${bg}"/><path fill="none" stroke="${l}" stroke-width="1.5" d="${LinaTexture.generate({mode:'dither',seed:11,cols:108,rows:192,scale:5,blank:.62,accent:0,grain:3}).base}"/></svg>`);
