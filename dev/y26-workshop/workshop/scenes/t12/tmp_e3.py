f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t12/t12.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("n.mix(n.map(g, .30, .72), (.006, .006, .011), (.075, .066, .115)))", "n.mix(n.map(g, .30, .72), (.006, .006, .010), (.046, .040, .070))); now = n('Value'); _f['now'] = now; age = n.math('SUBTRACT', now.outputs[0], x.outputs[2]); k = n.math('ADD', .10, n.math('MULTIPLY', .90, n.math('EXPONENT', n.math('MULTIPLY', age, -1.15)))); T = n.mix(rag, (1., 1., 1.), n('VectorMath', [T, None, None, k], operation='SCALE').outputs[0])")
sub("(np.arange(n) / n * 40)[:, None]", "_f['rib'][0][:, None]")
sub("K.move(S['ink'], sheet(turns(t) if t >= T0 - 1e-6 else -1.))", "K.move(S['ink'], sheet(turns(t) if t >= T0 - 1e-6 else -1.)); _f['now'].outputs[0].default_value = turns(t)")
sub("한 겹은 뒤의 하늘빛이 결을 따라 아주 조금 비치고, 겹치면 새까맣다. 그래서 획의 가장자리가 보인다. 가장자리는 펠트처럼 조금 거칠다", "갓 그은 한 겹은 뒤의 하늘빛이 결을 따라 조금 비치다가 곧 배어들어 검어지고, 겹치면 새까맣다. 그래서 획의 가장자리가 보인다. 가장자리는 펠트처럼 조금 거칠다")
open(f, 'w').write(s)
