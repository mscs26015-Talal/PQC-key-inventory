/*
 * Browser-side key parser and classifier.
 *
 * Mirrors features.py exactly: it reads the DER structure of a
 * SubjectPublicKeyInfo and returns four lengths. No algorithm name is used
 * as an input. The decision rules come from tree_rules.js (generated).
 *
 * Works in a browser (global KeyClassifier) and in Node (module.exports).
 */
(function (root) {
  "use strict";

  // Read one DER TLV starting at index i. Returns the tag, the start of the
  // value, and the value length.
  function readTLV(buf, i) {
    if (i + 1 >= buf.length) throw new Error("Truncated DER structure");
    var tag = buf[i];
    i += 1;
    var length = buf[i];
    i += 1;
    if (length & 0x80) {
      var n = length & 0x7f;
      if (n === 0 || n > 4 || i + n > buf.length) throw new Error("Unsupported DER length");
      length = 0;
      for (var k = 0; k < n; k++) length = length * 256 + buf[i + k];
      i += n;
    }
    return { tag: tag, start: i, length: length };
  }

  // Returns { total_len, oid_len, params_len, bitstring_len } from DER bytes
  // of a SubjectPublicKeyInfo. Throws an Error if the structure is not an SPKI.
  function featuresFromDer(buf) {
    var outer = readTLV(buf, 0);
    if (outer.tag !== 0x30) throw new Error("Not a DER SEQUENCE: expected a SubjectPublicKeyInfo");
    var body = buf.subarray(outer.start, outer.start + outer.length);

    var alg = readTLV(body, 0);
    if (alg.tag !== 0x30) throw new Error("Missing AlgorithmIdentifier SEQUENCE");
    var algBytes = body.subarray(alg.start, alg.start + alg.length);

    var oid = readTLV(algBytes, 0);
    if (oid.tag !== 0x06) throw new Error("Missing algorithm OBJECT IDENTIFIER");
    var paramsLen = alg.length - (oid.start + oid.length);

    var bits = readTLV(body, alg.start + alg.length);
    if (bits.tag !== 0x03) throw new Error("Missing subjectPublicKey BIT STRING");

    return {
      total_len: outer.length,
      oid_len: oid.length,
      params_len: paramsLen,
      bitstring_len: bits.length
    };
  }

  // Decode a PEM string into DER bytes. Returns null if the text is not PEM.
  function pemToDer(text) {
    var trimmed = text.replace(/^\s+/, "");
    if (trimmed.indexOf("-----BEGIN") !== 0) return null;
    var lines = trimmed.split(/\r?\n/).filter(function (ln) {
      return ln.trim() !== "" && ln.indexOf("-----") !== 0;
    });
    var b64 = lines.join("").replace(/[^A-Za-z0-9+/=]/g, "");
    var bin = root.atob ? root.atob(b64) : Buffer.from(b64, "base64").toString("binary");
    var out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  // Accepts raw file bytes (Uint8Array) and returns DER bytes, handling PEM
  // text or DER input the same way the Python loader does.
  function keyBytesFromFile(bytes) {
    var head = "";
    for (var i = 0; i < Math.min(bytes.length, 40); i++) head += String.fromCharCode(bytes[i]);
    if (head.replace(/^\s+/, "").indexOf("-----BEGIN") === 0) {
      var text = "";
      for (var j = 0; j < bytes.length; j++) text += String.fromCharCode(bytes[j]);
      return pemToDer(text);
    }
    return bytes;
  }

  // Full pipeline for text (PEM) or raw bytes. Returns the classification
  // result, or throws an Error with a readable message.
  function classifyKey(input) {
    var der = typeof input === "string" ? pemToDer(input) : keyBytesFromFile(input);
    if (!der) throw new Error("Could not read a PEM key. Paste a PEM public key or upload a DER file.");
    var f = featuresFromDer(der);
    if (typeof root.classifyTree !== "function") throw new Error("tree_rules.js is not loaded");
    var r = root.classifyTree(f);
    var action = r.family === "PQC"
      ? "Post-quantum key. Keep it under review as PQC research continues."
      : "Quantum-vulnerable key. Add to the migration list.";
    return { family: r.family, confidence: r.confidence, features: f, action: action };
  }

  var api = {
    readTLV: readTLV,
    featuresFromDer: featuresFromDer,
    pemToDer: pemToDer,
    keyBytesFromFile: keyBytesFromFile,
    classifyKey: classifyKey
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    root.KeyClassifier = api;
  }
})(typeof window !== "undefined" ? window : globalThis);
