import { test } from 'node:test';
import assert from 'node:assert/strict';
import { progressText, errorMessage } from '../src/view.js';
test('current valid progress',()=>assert.equal(progressText({jobId:'a',completed:2,total:3},'a'),'2 / 3'));
test('old job ignored',()=>assert.equal(progressText({jobId:'b',completed:2,total:3},'a'),null));
test('invalid payload ignored',()=>{for(const value of [null,{}, {jobId:'a',completed:4,total:3}])assert.equal(progressText(value,'a'),null)});
test('error displayed as text',()=>assert.equal(errorMessage(new Error('demo')),'Operation failed: demo'));
