// # 1. Cài git và k6 trên Amazon Linux 2023
// sudo dnf install -y git
// sudo dnf install -y https://dl.k6.io/rpm/repo.rpm
// sudo dnf install -y k6

// # 2. Mở giới hạn file descriptors
// ulimit -n 65535
// Chạy từ gốc repo:
// k6 run -e URL= -e SCENARIO=zipf tests/load-test/spike_test.js

import http from 'k6/http';
import exec from 'k6/execution';
import { sleep } from 'k6';
import { Counter, Rate, Trend } from 'k6/metrics';
import { SharedArray } from 'k6/data';

const BASE_URL = (__ENV.URL || '').replace(/\/$/, '');
const SCENARIO = __ENV.SCENARIO || 'zipf'; // zipf | uniform | negative | chaos
const QUICK = __ENV.QUICK === '1';
const WAIT_MIN = Number(__ENV.WAIT_MIN || 5);
const WAIT_MAX = Number(__ENV.WAIT_MAX || 10);
const MISS_OFFSET = Number(__ENV.MISS_OFFSET || 0);

const PROFILES = {
    zipf: { steps: [500, 1000, 2500, 5000], hold: 150, warmup: 270, pause: 0, groups: ['hot', 'cold'] },
    uniform: { steps: [50, 100, 200, 400], hold: 150, warmup: 0, pause: 0, groups: ['uniform'] },
    negative: { steps: [500, 1000], hold: 150, warmup: 270, pause: 0, groups: ['hot', 'cold', 'junk'] },
    chaos: { steps: [500], hold: 600, warmup: 270, pause: 90, groups: ['hot', 'miss'] },
    spike10k: { steps: [1000, 2500, 5000, 10000], hold: 150, warmup: 270, pause: 0, groups: ['hot', 'cold'] },
};

const P = PROFILES[SCENARIO];
if (!BASE_URL) throw new Error('Thiếu -e URL=...');
if (!P) throw new Error(`SCENARIO không hợp lệ: ${SCENARIO}`);

const STEPS = QUICK ? [10, 20] : P.steps;
const RAMP = QUICK ? 3 : 30;
const HOLD = QUICK ? 7 : P.hold;
const WARMUP = P.warmup && QUICK ? 10 : P.warmup;
const PAUSE = QUICK ? 0 : P.pause;

const keys = new SharedArray('mssv', () => {
    const arr = [...new Set(open('../../data/raw/mssv_list.txt').split(/\s+/).filter(Boolean))].sort();
    let s = 24110376;
    const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647;
    for (let i = arr.length - 1; i > 0; i--) {
        const j = Math.floor(rnd() * (i + 1));
        [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
});
const HOT = Math.floor(keys.length / 5);
const COLD = keys.length - HOT;

const lat = new Trend('lat', true);
const reqs = new Counter('reqs');
const errors = new Rate('errors');
const CODES = ['200', '200_stale', '400', '404', '429', '500_502', '503', 'other'];
const counters = Object.fromEntries(CODES.map((c) => [c, new Counter(`code_${c}`)]));

const thresholds = {};
const tagSets = [];
STEPS.forEach((users, i) => {
    for (const group of ['all', ...P.groups]) {
        const tag = group === 'all' ? `{step:${i}}` : `{step:${i},group:${group}}`;
        tagSets.push({ users, group, tag });
        thresholds[`lat${tag}`] = ['max>=0'];
        thresholds[`errors${tag}`] = ['rate>=0'];
        for (const m of ['reqs', ...CODES.map((c) => `code_${c}`)]) thresholds[`${m}${tag}`] = ['count>=0'];
    }
});

const scenarios = {
    load: {
        executor: 'ramping-vus',
        exec: 'load',
        startTime: `${WARMUP + PAUSE}s`,
        startVUs: 0,
        stages: STEPS.flatMap((target) => [{ duration: `${RAMP}s`, target }, { duration: `${HOLD}s`, target }]),
    },
};
if (WARMUP) {
    scenarios.warmup = {
        executor: 'constant-arrival-rate',
        exec: 'warmup',
        rate: 80,
        timeUnit: '1s',
        duration: `${Math.min(WARMUP - (QUICK ? 0 : 10), Math.ceil(HOT / 80))}s`,
        preAllocatedVUs: 100,
        maxVUs: 300,
    };
}

export const options = {
    scenarios,
    thresholds,
    discardResponseBodies: true,
    summaryTrendStats: ['p(50)', 'p(95)', 'p(99)', 'max'],
};

const lookupUrl = (id) => `${BASE_URL}/results?mssv=${id}`;

export function warmup() {
    http.get(lookupUrl(keys[exec.scenario.iterationInTest % HOT]), { tags: { name: 'warmup' } });
}

function pick() {
    const n = exec.scenario.iterationInTest;
    if (SCENARIO === 'uniform') {
        if (n >= keys.length) exec.test.abort('Đã hết MSSV chưa gọi');
        return { id: keys[n], group: 'uniform', expected: 200 };
    }
    if (SCENARIO === 'negative' && Math.random() < 0.12) {
        return Math.random() < 0.2
            ? { id: 'abc', group: 'junk', expected: 400 }
            : { id: `9999${String(Math.floor(Math.random() * 200)).padStart(4, '0')}`, group: 'junk', expected: 404 };
    }
    if (Math.random() < 0.8) {
        return { id: keys[Math.floor(Math.random() * HOT)], group: 'hot', expected: 200 };
    }
    if (SCENARIO === 'chaos') {
        if (MISS_OFFSET + n >= COLD) exec.test.abort('Đã hết MSSV chưa gọi');
        return { id: keys[HOT + MISS_OFFSET + n], group: 'miss', expected: 200 };
    }
    return { id: keys[HOT + Math.floor(Math.random() * COLD)], group: 'cold', expected: 200 };
}

export function load() {
    const t = (Date.now() - exec.scenario.startTime) / 1000;
    const step = Math.floor(t / (RAMP + HOLD));
    const { id, group, expected } = pick();

    const res = http.get(lookupUrl(id), {
        tags: { name: `lookup_${group}` },
        responseCallback: http.expectedStatuses(expected),
    });

    if (step < STEPS.length && t % (RAMP + HOLD) >= RAMP) {
        const tags = { step: String(step), group };
        const s = res.status;
        const rawCode = s === 500 || s === 502 ? '500_502' : String(s);
        const code = CODES.includes(rawCode) ? rawCode : 'other';

        lat.add(res.timings.duration, tags);
        reqs.add(1, tags);
        errors.add(s !== expected, tags);
        for (const c of CODES) {
            const hit = c === '200_stale' ? s === 200 && res.headers['X-Cache-Status'] === 'STALE' : c === code;
            counters[c].add(hit ? 1 : 0, tags);
        }
    }
    sleep(WAIT_MIN + Math.random() * (WAIT_MAX - WAIT_MIN));
}

export function handleSummary(data) {
    const val = (name, key) => data.metrics[name]?.values?.[key] ?? 0;
    const head = ['users', 'group', 'requests', 'avg_rps', 'p50_ms', 'p95_ms', 'p99_ms', ...CODES, 'error_pct'];
    const rows = tagSets.flatMap(({ users, group, tag }) => {
        const n = val(`reqs${tag}`, 'count');
        return n ? [[
            users, group, n, (n / HOLD).toFixed(1),
            ...['p(50)', 'p(95)', 'p(99)'].map((p) => val(`lat${tag}`, p).toFixed(1)),
            ...CODES.map((c) => val(`code_${c}${tag}`, 'count')),
            (100 * val(`errors${tag}`, 'rate')).toFixed(2),
        ]] : [];
    });

    const format = (sep) => [head, ...rows].map((r) => r.join(sep)).join('\n') + '\n';
    return {
        stdout: `\nKịch bản: ${SCENARIO}\n${format(' | ')}`,
        [`k6_report_${SCENARIO}.csv`]: format(','),
    };
}