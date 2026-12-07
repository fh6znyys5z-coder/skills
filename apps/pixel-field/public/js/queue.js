// Çevrimdışı işlem kuyruğu (IndexedDB). Hem sayfada hem Service Worker'da kullanılır.
// Her işlem benzersiz op_id taşır; sunucu aynı op_id'yi ikinci kez uygulamaz (idempotent).
(function (root) {
  var DB = 'pixel-field', STORE = 'ops', VER = 1;
  function open() {
    return new Promise(function (res, rej) {
      var r = indexedDB.open(DB, VER);
      r.onupgradeneeded = function () {
        var db = r.result;
        if (!db.objectStoreNames.contains(STORE)) db.createObjectStore(STORE, { keyPath: 'op_id' });
      };
      r.onsuccess = function () { res(r.result); };
      r.onerror = function () { rej(r.error); };
    });
  }
  function tx(mode, fn) {
    return open().then(function (db) {
      return new Promise(function (res, rej) {
        var t = db.transaction(STORE, mode), s = t.objectStore(STORE), out;
        out = fn(s);
        t.oncomplete = function () { res(out && 'result' in out ? out.result : out); };
        t.onerror = function () { rej(t.error); };
      });
    });
  }
  function uuid() {
    if (root.crypto && root.crypto.randomUUID) return root.crypto.randomUUID();
    return 'op-' + Date.now() + '-' + Math.random().toString(16).slice(2);
  }
  var Q = {
    add: function (type, payload, uid) {
      var op = { op_id: uuid(), uid: uid, type: type, payload: Object.assign({ at: new Date().toISOString() }, payload || {}), queued_at: Date.now(), tries: 0 };
      return tx('readwrite', function (s) { s.put(op); }).then(function () { return op; });
    },
    all: function (uid) {
      return tx('readonly', function (s) { return s.getAll(); }).then(function (list) {
        return (list || []).filter(function (o) { return uid == null || o.uid === uid; }).sort(function (a, b) { return a.queued_at - b.queued_at; });
      });
    },
    remove: function (ids) { return tx('readwrite', function (s) { ids.forEach(function (id) { s.delete(id); }); }); },
    bump: function (op) { op.tries = (op.tries || 0) + 1; return tx('readwrite', function (s) { s.put(op); }); },
    count: function (uid) { return Q.all(uid).then(function (l) { return l.length; }); },
    clear: function () { return tx('readwrite', function (s) { s.clear(); }); },
    // Kuyruğu sunucuya gönderir. Yalnızca oturumdaki kullanıcının işlemleri gönderilir
    // (aynı cihazı kullanan başka bir personelin kayıtları karışmaz).
    // Dönüş: { sent, failed: [{op, error}], remaining }
    flush: function (uid) {
      var who = uid != null ? Promise.resolve(uid) : fetch('/api/auth/me', { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : null; }).then(function (d) { return d && d.user ? d.user.id : -1; });
      return who.then(function (id) { uid = id; return Q.all(id); }).then(function (ops) {
        if (!ops.length) return { sent: 0, failed: [], remaining: 0 };
        var batch = ops.slice(0, 200);
        return fetch('/api/me/sync', {
          method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ops: batch.map(function (o) { return { op_id: o.op_id, type: o.type, payload: o.payload }; }) })
        }).then(function (r) {
          if (!r.ok) throw new Error('sync ' + r.status);
          return r.json();
        }).then(function (data) {
          var done = [], failed = [], byId = {}, okN = 0;
          batch.forEach(function (o) { byId[o.op_id] = o; });
          data.results.forEach(function (x) {
            if (x.ok) okN++;
            if (x.ok || x.permanent) done.push(x.op_id);
            if (!x.ok) failed.push({ op: byId[x.op_id], error: x.error, permanent: x.permanent });
          });
          return Q.remove(done).then(function () { return Q.count(uid); }).then(function (remaining) {
            return { sent: okN, failed: failed, remaining: remaining };
          });
        });
      });
    }
  };
  root.PXQueue = Q;
})(typeof self !== 'undefined' ? self : window);
