import {sum} from './work.mjs';
self.onmessage=({data:[begin,end]})=>self.postMessage(sum(begin,end));
