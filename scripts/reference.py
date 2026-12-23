"""Capture a lightweight main-thread reference, independently of the extension."""
import os
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    page=b.new_page()
    result=page.evaluate('''async () => {
        const rows = [];
        for (const lines of [80,1,80,1,80,1,80,1]) {
          let count=0, maxGap=0, last=performance.now(), start=last;
          for(let i=0; i<80; i++){
            for(let j=0; j<120; j++){
              const cx=-2+j/40,cy=-1.2+i*0.03;
              let x=0,y=0,n=0;
              while(x*x+y*y<=4 && n<256){
                const next=x*x-y*y+cx; y=2*x*y+cy;x=next;n++;
              }
              count+=n;
            }
            if((i+1)%lines===0){
              await new Promise(done=>setTimeout(done,0));
              const now=performance.now();
              maxGap=Math.max(maxGap,now-last);last=now;
            }
          }
          rows.push({lines,count,elapsedMs:+(last-start).toFixed(2),yieldGapMs:+maxGap.toFixed(2)});
        }
        return rows;
    }''')
    assert len(set(r['count'] for r in result))==1
    Path('story/reference.json').write_text(json.dumps(dict(browser='Headless Chromium '+b.version,rows=result),indent=2)+'\n')
    b.close()
