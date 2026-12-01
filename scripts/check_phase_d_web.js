/* Run exact scientific filtering and CSV serialization contracts without browser dependencies. */
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
const root=path.resolve(__dirname,'..');
const source=fs.readFileSync(path.join(root,'assets/explorer.js'),'utf8');
const context={};
vm.createContext(context);
vm.runInContext(source.slice(source.indexOf('const present'),source.indexOf('const labels'))+
  source.slice(source.indexOf('const choose'),source.indexOf('function matches(r,f)'))+
  source.slice(source.indexOf('function csvRows'),source.indexOf("const bPath")),context);
const check=(name, ...args)=>context[name](...args);
const testRecord={
  frequency_ghz:'1.365', frequency_low_ghz:'1.221', frequency_high_ghz:'1.509',
  frequency_bounds_type:'derived_nominal_center_plus_minus_half_bandwidth',
};
assert.equal(check('matchesFrequency',testRecord,{frequencyMode:'reference',fmin:'1.45',fmax:'1.46'}),false);
assert.equal(check('matchesFrequency',testRecord,{frequencyMode:'band',fmin:'1.45',fmax:'1.46'}),true);
const unverified={...testRecord,frequency_bounds_type:'legacy_band_unverified'};
assert.equal(check('matchesFrequency',unverified,{frequencyMode:'band',fmin:'1.45',fmax:'1.46'}),false);
assert.equal(check('matchesFrequency',unverified,{frequencyMode:'bandAll',fmin:'1.45',fmax:'1.46'}),true);
assert.equal(check('matchesFrequency',{}, {frequencyMode:'unknownReference'}),true);
assert.equal(check('matchesFrequency',{}, {frequencyMode:'reference',fmin:'1'}),false);
const raw='source_id,gaia,note,value\r\ns1,6050296829033196032,"line 1, ""A""\nline 2",0.00061\r\ns2,,missing,\r\n';
const reordered=check('selectedCSV',raw,'source_id',['s2','s1']);
assert.equal(reordered,'"source_id","gaia","note","value"\r\n"s2","","missing",""\r\n"s1","6050296829033196032","line 1, ""A""\nline 2","0.00061"\r\n');
assert.equal(check('selectedCSV',raw,'source_id',[]),'"source_id","gaia","note","value"\r\n');
assert.throws(()=>check('selectedCSV',raw,'source_id',['absent']),/CSV key mismatch/);
assert.throws(()=>check('selectedCSV',raw,'absent',[]),/CSV key mismatch/);
console.log('PASS: reference versus band filters, unknown frequency, exact CSV quoting, precision, selected ID order and empty results.');
