// One invocation per legal Entity question. Zero requests an exact CPU retry.
@group(0) @binding(0) var<storage,read> offset: array<u32>;
@group(0) @binding(1) var<storage,read> edges: array<u32>;
@group(0) @binding(2) var<storage,read> farthest: array<u32>;
@group(0) @binding(3) var<storage,read> questions: array<vec2<u32>>;
@group(0) @binding(4) var<storage,read_write> masks: array<u32>;

fn search(q: vec2<u32>) -> u32 {
    let start = min(q.x, q.y);
    let goal = max(q.x, q.y);
    if (start == 0u) { return 7u; }
    if (start == goal) { return 2u; }
    if (farthest[start] < goal) { return 7u; }

    var stack: array<u32, 8>;
    stack[0] = start;
    var top = 1u;
    var visited = 0u;
    while (top > 0u) {
        top--;
        let v = stack[top];
        for (var i = offset[v]; i < offset[v + 1u]; i++) {
            if (visited == 48u) { return 0u; }
            visited++;
            let u = edges[i];
            if (u == goal) { return select(4u, 1u, q.x < q.y); }
            if (u > goal) { break; }
            if (farthest[u] >= goal) {
                if (top == 8u) { return 0u; }
                stack[top] = u;
                top++;
            }
        }
    }
    return 7u;
}

@compute @workgroup_size(64)
fn main(@builtin(global_invocation_id) ix: vec3<u32>) {
    if (ix.x < arrayLength(&questions)) {
        masks[ix.x] = search(questions[ix.x]);
    }
}
