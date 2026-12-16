const assert = require('node:assert/strict');
const test = require('node:test');
const { read, save, fillRecognizedFields } = require('../static/js/math2_handwriting_drafts.js');
class Store extends Map {
    get length() { return this.size; }
    key(i) { return Array.from(this.keys())[i]; }
    setItem(k,v) { this.set(k,v); }
    getItem(k) { return this.get(k); }
    removeItem(k) { this.delete(k); }
}
const png = 'data:image/png;base64,AAAA';
function key(n) { return n.toString(16).padStart(64,'0'); }

test('same question restores only its draft; another version and clear do not restore it', () => {
    const store = new Store();
    assert.equal(save(store,key(6),png),true);
    assert.equal(read(store,key(7)),null);
    assert.equal(read(store,key(6)),png);
    assert.equal(save(store,key(6),null),true);
    assert.equal(read(store,key(6)),null);
});
test('bounded tab storage does not evict unrelated data', () => {
    const store = new Store([['unrelated','keep']]);
    for(let i=0;i<12;i++) assert.equal(save(store,key(i),png),true);
    assert.equal(store.size,9);
    assert.equal(read(store,key(3)),null);
    assert.equal(read(store,key(4)),png);
    assert.equal(store.get('unrelated'),'keep');
    assert.equal(save(store,key(20),'https://irrelevant'),false);
});
test('all three values are shown together; a newer OCR can replace only its own prior values', () => {
    const fields = ['a1','d','n'].map(k=>[k,{value:'',dataset:{}}]);
    const changes = [];
    const first = {a1:'23',d:'-3/2',n:17};
    assert.equal(fillRecognizedFields(fields,first,f=>changes.push(f.value)),true);
    assert.deepEqual(changes,['23','-3/2','17']);
    assert.equal(fillRecognizedFields(fields,{a1:23,d:'-3/2'},()=>{}),false);
    assert.equal(fillRecognizedFields(fields,{...first,n:18},()=>{}),true);
    fields[0][1].value = 'typed input';
    assert.equal(fillRecognizedFields(fields,{...first,n:16},()=>{}),false);
    assert.equal(fields[2][1].value,'18');
    assert.equal(fields[0][1].value,'typed input');
});
