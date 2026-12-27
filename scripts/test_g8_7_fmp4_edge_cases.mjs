#!/usr/bin/env node
/**
 * G8.7 — Deterministic synthetic fMP4 edge-case tests for web/src/verification/mp4_demux.ts.
 * Tests:
 *  1. Multi-traf implicit base-data-offset rules
 *  2. B-frame fragments with positive & negative signed CTO (trun v1)
 *  3. Missing/zero sample flags (never falsely marked as keyframe)
 *  4. Parser limits (>512 moof boxes and moof >4 MiB)
 *  5. Malformed trun (excessive count, negative/invalid offset, zero size, truncated entries)
 */
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const TMP_BUNDLE = "/tmp/g8_7_demux.mjs";
execFileSync(
  "npx",
  [
    "--yes",
    "esbuild",
    "web/src/verification/mp4_demux.ts",
    "--bundle",
    "--format=esm",
    "--target=es2022",
    `--outfile=${TMP_BUNDLE}`,
  ],
  { stdio: "inherit" }
);

const { demuxOpfsMoov } = await import(pathToFileURL(TMP_BUNDLE).href);

function u32(v) {
  const b = Buffer.alloc(4);
  b.writeUInt32BE(v >>> 0, 0);
  return b;
}
function i32(v) {
  const b = Buffer.alloc(4);
  b.writeInt32BE(v | 0, 0);
  return b;
}
function u16(v) {
  const b = Buffer.alloc(2);
  b.writeUInt16BE(v & 0xffff, 0);
  return b;
}
function box(type, ...parts) {
  const payload = Buffer.concat(parts);
  return Buffer.concat([u32(8 + payload.length), Buffer.from(type, "ascii"), payload]);
}
function fullbox(type, ver, flags, ...parts) {
  const vf = ((ver & 0xff) << 24) | (flags & 0xffffff);
  return box(type, u32(vf), ...parts);
}
function memFile(buf) {
  const u8 = new Uint8Array(buf.buffer, buf.byteOffset, buf.byteLength);
  return {
    size: () => u8.length,
    readAt: (off, len) => {
      if (off < 0 || off >= u8.length) return new Uint8Array(0);
      return u8.slice(off, Math.min(u8.length, off + len));
    },
  };
}

function makeTrak(trackId, handler, timescale, codecTag = "avc1") {
  const tkhd = fullbox("tkhd", 0, 3, u32(0), u32(0), u32(trackId), u32(0), u32(0), Buffer.alloc(8), Buffer.alloc(44));
  const mdhd = fullbox("mdhd", 0, 0, u32(0), u32(0), u32(timescale), u32(0), u32(0));
  const hdlr = fullbox("hdlr", 0, 0, u32(0), Buffer.from(handler, "ascii"), Buffer.alloc(12));
  const entry =
    handler === "vide"
      ? box(codecTag, Buffer.alloc(24), u16(320), u16(240), Buffer.alloc(50))
      : box(codecTag, Buffer.alloc(16), u16(2), u16(16), u32(0), u32(48000 << 16));
  const stsd = fullbox("stsd", 0, 0, u32(1), entry);
  const stts = fullbox("stts", 0, 0, u32(0));
  const stsc = fullbox("stsc", 0, 0, u32(0));
  const stsz = fullbox("stsz", 0, 0, u32(0), u32(0));
  const stco = fullbox("stco", 0, 0, u32(0));
  const stbl = box("stbl", stsd, stts, stsc, stsz, stco);
  const minf = box("minf", stbl);
  const mdia = box("mdia", mdhd, hdlr, minf);
  return box("trak", tkhd, mdia);
}

function makeTrex(trackId, dur = 0, size = 0, flags = 0) {
  return fullbox("trex", 0, 0, u32(trackId), u32(1), u32(dur), u32(size), u32(flags));
}

// 1. Multi-traf implicit base-data-offset
{
  const ftyp = box("ftyp", Buffer.from("isom"), u32(0), Buffer.from("isom"));
  const mvex = box("mvex", makeTrex(1, 1000, 0, 0x00010000), makeTrex(2, 1024, 0, 0));
  const moov = box("moov", makeTrak(1, "vide", 30000), makeTrak(2, "soun", 48000, "mp4a"), mvex);

  // Build traf1 (track 1, 2 samples of 10B, 20B) and traf2 (track 2, 1 sample of 30B)
  // Neither sets base-data-offset-present nor default-base-is-moof.
  const tfhd1 = fullbox("tfhd", 0, 0, u32(1));
  const tfdt1 = fullbox("tfdt", 0, 0, u32(0));
  const trun1 = fullbox("trun", 0, 0x000201, u32(2), u32(0), u32(10), u32(20)); // data_offset=0 placeholder
  const tfhd2 = fullbox("tfhd", 0, 0, u32(2));
  const tfdt2 = fullbox("tfdt", 0, 0, u32(0));
  const trun2 = fullbox("trun", 0, 0x000200, u32(1), u32(30)); // NO data_offset -> implicit = end of traf1!
  const traf1 = box("traf", tfhd1, tfdt1, trun1);
  const traf2 = box("traf", tfhd2, tfdt2, trun2);
  const moofSize = 8 + 16 + traf1.length + traf2.length;
  const mdatPayloadOffset = ftyp.length + moov.length + moofSize + 8;
  const relOff = mdatPayloadOffset - (ftyp.length + moov.length);
  const trun1Fixed = fullbox("trun", 0, 0x000201, u32(2), u32(relOff), u32(10), u32(20));
  const moof = box("moof", fullbox("mfhd", 0, 0, u32(1)), box("traf", tfhd1, tfdt1, trun1Fixed), traf2);
  const mdat = box("mdat", Buffer.alloc(60, 0xaa));
  const full = Buffer.concat([ftyp, moov, moof, mdat]);

  const res = demuxOpfsMoov(memFile(full));
  assert(res && res.video && res.audio);
  assert.deepEqual(res.video.sampleOffsets, [mdatPayloadOffset, mdatPayloadOffset + 10]);
  assert.deepEqual(res.video.sampleSizes, [10, 20]);
  assert.deepEqual(res.audio.sampleOffsets, [mdatPayloadOffset + 30]);
  assert.deepEqual(res.audio.sampleSizes, [30]);
  assert.equal(res.fragmentLimitReached, false);
  console.log("PASS 1: multi-traf implicit base-data-offset");
}

// 2. B-frame fragments with positive and negative signed CTO (trun v1)
{
  const ftyp = box("ftyp", Buffer.from("isom"), u32(0), Buffer.from("isom"));
  const mvex = box("mvex", makeTrex(1, 1000, 16, 0x00010000));
  const moov = box("moov", makeTrak(1, "vide", 1000), mvex);
  const tfhd = fullbox("tfhd", 0, 0x020000, u32(1));
  const tfdt = fullbox("tfdt", 0, 0, u32(1000));
  // 3 samples: DTS = 1000, 2000, 3000; CTO = +2000, -1000, 0 => PTS = 3000, 1000, 3000
  const trun = fullbox(
    "trun",
    1,
    0x000805, // data_offset | first_sample_flags | sample_composition_time_offsets
    u32(3),
    u32(0),
    u32(0x02000000), // sync
    i32(2000),
    i32(-1000),
    i32(0)
  );
  const traf = box("traf", tfhd, tfdt, trun);
  const moofSize = 8 + 16 + traf.length;
  const trunFixed = fullbox(
    "trun",
    1,
    0x000805,
    u32(3),
    u32(moofSize + 8),
    u32(0x02000000),
    i32(2000),
    i32(-1000),
    i32(0)
  );
  const moof = box("moof", fullbox("mfhd", 0, 0, u32(1)), box("traf", tfhd, tfdt, trunFixed));
  const mdat = box("mdat", Buffer.alloc(48, 0xbb));
  const res = demuxOpfsMoov(memFile(Buffer.concat([ftyp, moov, moof, mdat])));
  assert(res && res.video);
  assert.deepEqual(res.video.sampleTimestampsUs, [3_000_000, 1_000_000, 3_000_000]);
  assert.deepEqual([...res.video.syncSamples], [0]);
  console.log("PASS 2: B-frame positive/negative CTO (trun v1) & sync flag");
}

// 3. Missing/zero sample flags -> never falsely marked as keyframe
{
  const ftyp = box("ftyp", Buffer.from("isom"), u32(0), Buffer.from("isom"));
  const mvex = box("mvex", makeTrex(1, 1000, 16, 0)); // flags = 0
  const moov = box("moov", makeTrak(1, "vide", 1000), mvex);
  const tfhd = fullbox("tfhd", 0, 0x020000, u32(1));
  const trun = fullbox("trun", 0, 0x000001, u32(2), u32(0));
  const traf = box("traf", tfhd, trun);
  const moofSize = 8 + 16 + traf.length;
  const trunFixed = fullbox("trun", 0, 0x000001, u32(2), u32(moofSize + 8));
  const moof = box("moof", fullbox("mfhd", 0, 0, u32(1)), box("traf", tfhd, trunFixed));
  const mdat = box("mdat", Buffer.alloc(32, 0xcc));
  const res = demuxOpfsMoov(memFile(Buffer.concat([ftyp, moov, moof, mdat])));
  assert(res && res.video);
  assert.equal(res.video.sampleSizes.length, 2);
  assert.equal(res.video.syncSamples.size, 0);
  console.log("PASS 3: zero/missing sample flags never marked as keyframe");
}

// 4a. >512 moof boxes
{
  const ftyp = box("ftyp", Buffer.from("isom"), u32(0), Buffer.from("isom"));
  const mvex = box("mvex", makeTrex(1, 1000, 4, 0x00010000));
  const moov = box("moov", makeTrak(1, "vide", 1000), mvex);
  const parts = [ftyp, moov];
  for (let i = 0; i < 513; i++) {
    const tfhd = fullbox("tfhd", 0, 0x020000, u32(1));
    const trun = fullbox("trun", 0, 0x000001, u32(1), u32(0));
    const moof = box("moof", fullbox("mfhd", 0, 0, u32(i + 1)), box("traf", tfhd, trun));
    const mdat = box("mdat", Buffer.alloc(4, 0xdd));
    parts.push(moof, mdat);
  }
  const res = demuxOpfsMoov(memFile(Buffer.concat(parts)));
  assert(res && res.fragmentLimitReached === true);
  assert.match(res.fragmentLimitReason, /512 moof boxes/);
  console.log("PASS 4a: >512 moof boxes triggers explicit fragmentLimitReached");
}

// 4b. moof > 4 MiB
{
  const ftyp = box("ftyp", Buffer.from("isom"), u32(0), Buffer.from("isom"));
  const mvex = box("mvex", makeTrex(1, 1000, 4, 0x00010000));
  const moov = box("moov", makeTrak(1, "vide", 1000), mvex);
  const bigMoof = box("moof", fullbox("mfhd", 0, 0, u32(1)), Buffer.alloc(4 * 1024 * 1024 + 16));
  const res = demuxOpfsMoov(memFile(Buffer.concat([ftyp, moov, bigMoof])));
  assert(res && res.fragmentLimitReached === true);
  assert.match(res.fragmentLimitReason, /exceeds parser limit/);
  console.log("PASS 4b: moof >4 MiB triggers explicit fragmentLimitReached");
}

// 5. Malformed trun (excessive count, negative offset, zero size, truncated entries)
{
  const ftyp = box("ftyp", Buffer.from("isom"), u32(0), Buffer.from("isom"));
  const mvex = box("mvex", makeTrex(1, 0, 0, 0));
  const moov = box("moov", makeTrak(1, "vide", 1000), mvex);
  const badTruns = [
    [fullbox("trun", 0, 0x000200, u32(2_000_000)), 0], // excessive sample_count
    [fullbox("trun", 0, 0x000201, u32(1), i32(-999999), u32(10)), 0], // negative out-of-bounds offset
    [fullbox("trun", 0, 0x000201, u32(1), u32(0), u32(0)), 0], // zero sample size
    [fullbox("trun", 0, 0x000200, u32(5), u32(10)), 1], // truncated entries: stops safely after 1st valid entry
  ];
  for (const [trun, maxExpected] of badTruns) {
    const tfhd = fullbox("tfhd", 0, 0x020000, u32(1));
    const moof = box("moof", fullbox("mfhd", 0, 0, u32(1)), box("traf", tfhd, trun));
    const mdat = box("mdat", Buffer.alloc(16, 0xee));
    const res = demuxOpfsMoov(memFile(Buffer.concat([ftyp, moov, moof, mdat])));
    assert(res && res.video);
    assert(res.video.sampleSizes.length <= maxExpected, `got ${res.video.sampleSizes.length} > ${maxExpected}`);
  }
  console.log("PASS 5: malformed trun cases fail safely with 0 samples");
}

console.log("ALL G8.7 EDGE-CASE TESTS PASSED");
