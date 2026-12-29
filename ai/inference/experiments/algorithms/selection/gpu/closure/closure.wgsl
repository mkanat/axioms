// Each level contains only vertices whose successors were finished earlier.
// The stride is measured in 32-bit words. Each vertex is reachable from itself.
struct Layer { first: u32, stride: u32, n: u32 }
@group(0) @binding(0) var<uniform> layer: Layer;
@group(0) @binding(1) var<storage,read> offsets: array<u32>;
@group(0) @binding(2) var<storage,read> edges: array<u32>;
@group(0) @binding(3) var<storage,read_write> bits: array<u32>;

@compute @workgroup_size(64)
fn build(@builtin(global_invocation_id) pos: vec3u) {
    let v = layer.first + pos.y;
    let word = pos.x;
    if word >= layer.stride { return; }
    // A successor always has a smaller number. Clear unused high words
    // because this storage can still contain the previous trial's answers.
    var value = 0u;
    if word <= v/32u {
        if word == v/32u { value = 1u << (v%32u); }
        for (var e = offsets[v]; e < offsets[v+1u]; e++) {
            value |= bits[edges[e]*layer.stride + word];
        }
    }
    bits[v*layer.stride + word] = value;
}

@group(0) @binding(4) var<storage,read> questions: array<vec2u>;
@group(0) @binding(5) var<storage,read_write> answers: array<u32>;

@compute @workgroup_size(64)
fn lookup(@builtin(global_invocation_id) pos: vec3u) {
    if pos.x >= layer.n { return; }
    let q = questions[pos.x];
    let u = max(q.x,q.y);
    let v = min(q.x,q.y);
    let found = bits[u*layer.stride+v/32u] & (1u << (v%32u));
    let preference = select(4u,1u,q.x > q.y);
    answers[pos.x] = select(select(7u,preference,found != 0u),2u,u == v);
}
