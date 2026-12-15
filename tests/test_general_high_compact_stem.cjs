const assert = require('node:assert/strict');
const test = require('node:test');
const {splitMultipart,pairItems,blocks}=require('../static/js/general_high_compact_stem.js');

test('short independent parts pair; dependent and long parts stand alone',()=>{
  const s='已知 $A(8,0)$、$B(0,6)$。\n如圖，每隔 2 單位畫平行線。\n(1) 求距離。\n(2) 求 n。\n(3) 承上題，求直線方程式。';
  const {stem,items}=splitMultipart(s,true);
  assert.equal(stem,'已知 $A(8,0)$、$B(0,6)$。\n如圖，每隔 2 單位畫平行線。');
  assert.deepEqual(items.map(it=>it.body),['求距離。','求 n。','承上題，求直線方程式。']);
  assert.deepEqual(pairItems(items).map(row=>row.length),[2,1]);
});

test('never treats math, repeat markers or single-answer options as separate questions',()=>{
  const math='已知 $f(1)+ (2) = 0$ 與 \\[ (3) \\]。\n(1) 計算 $f(1)$。\n(2) 計算 $f(2)$。';
  assert.deepEqual(splitMultipart(math,true).items.map(it=>it.marker),['(1)','(2)']);
  assert.equal(splitMultipart('有 (1) 甲、(2) 乙。',false).items.length,0);
  assert.equal(splitMultipart('(1) 前置 (1) 重複 (2) 第二',true).items.length,0);
  assert.equal(splitMultipart('(1) 單問',true).stem,'(1) 單問');
});

test('legacy table syntax renders structured rows without touching math bars',()=>{
  const rows=blocks('已知：\n| 名稱 | 數值 |\n| --- | --- |\n| 絕對值 | $|x|$ |\n求 x。');
  assert.deepEqual(rows,[{text:'已知：'},{headers:['名稱','數值'],rows:[['絕對值','$|x|$']]},{text:'求 x。'}]);
  const bad='| 名稱 | 數值 |\n| --- | --- |\n| 壞列 |';
  assert.deepEqual(blocks(bad),[{text:bad}]);
});
