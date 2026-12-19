
/* ورقة نحو — render the sheet and its key from the content bundle. No network, no storage. */
(function () {
  var C = window.WN_CONTENT || { lessons: [] };
  var M = C.meta || {};
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]; }); }
  function lessonFromUrl(){
    var p = new URLSearchParams(location.search);
    var id = p.get('l') || (document.body.getAttribute('data-lesson') || '');
    var found = null;
    (C.lessons || []).forEach(function (L) { if (L.id === id) found = L; });
    if (id && !found) return null;
        return found || (C.lessons || [])[0];
  }
  var L = lessonFromUrl();
if (!L) {
    document.title = 'الورقة غير موجودة | ورقة نحو';
    var h = document.getElementById('lesson-heading');
    if (h) h.textContent = 'الورقة غير موجودة';
    var s = document.getElementById('lesson-source');
    if (s) s.textContent = 'الرابط اللي فتحته مش بيوصل لورقة على الموقع. ارجع لصفحة كل الأوراق.';
    return;
}
      if (!L) return;

  var AR = ['١','٢','٣','٤','٥','٦','٧','٨','٩','١٠','١١','١٢'];
  function ar(n){ return AR[n-1] || String(n); }

  document.title = 'ورقة عمل نحو ' + (L.grade || '') + ' — ' + L.title + ' | مفتاح الإجابة ورقم صفحة الكتاب';
  var h = document.getElementById('lesson-heading');
  if (h) h.textContent = 'ورقة عمل نحو: ' + L.title;
  var BOOK = L.book || M.book, BOOKURL = L.url || M.url;
  function creditFooter(){
    var bc = document.getElementById('book-credit');
    if (bc && BOOK && BOOKURL) bc.innerHTML = 'الكتاب: <a href="' + esc(BOOKURL) + '" target="_blank" rel="noopener">' + esc(BOOK) + '</a>';
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', creditFooter); else creditFooter();
  var s = document.getElementById('lesson-source');
  if (s) s.innerHTML = esc(L.bookLesson) + ' · ' + esc(L.section) + ' · صفحة ' + L.bookPages.join('، ') +
      ' من <a href="' + esc(BOOKURL) + '" target="_blank" rel="noopener">' + esc(BOOK) + '</a>';

  function sourceLine(){
    return esc(L.bookLesson) + ' · ' + esc(L.section) + ' · كتاب الوزارة صفحة ' + L.bookPages.join('، ');
  }

  function sheet(){
    var o = '<article class="sheet" id="sheet"><div class="sh-meta">' +
      '<span>المدرسة: .................</span><span>الاسم: .................</span>' +
      '<span>الصف: .................</span><span>التاريخ: .................</span></div>' +
      '<h2>' + esc(L.title) + '</h2><div class="sh-src">' + sourceLine() + '</div><ol>';
    L.items.forEach(function (it) {
      o += '<li><div>' + esc(it.stem) + '</div><div class="opts">';
      if (it.type === 'tf') {
        o += '<span><i class="box"></i>صح</span><span><i class="box"></i>خطأ</span>';
      } else {
        it.options.forEach(function (op) { o += '<span><i class="box"></i>' + esc(op) + '</span>'; });
      }
      o += '</div></li>';
    });
    o += '</ol></article>';
    return o;
  }

  function key(){
    var o = '<article class="sheet key-sheet" id="key"><h2>مفتاح الإجابة — ' + esc(L.title) + '</h2>' +
      '<div class="sh-src">' + sourceLine() + '</div>' +
      '<table class="key"><thead><tr><th>السؤال</th><th>الإجابة</th><th>ما ينبغي أن يعرفه التلميذ</th><th>صفحة الكتاب</th></tr></thead><tbody>';
    L.items.forEach(function (it) {
      var ans = it.type === 'tf' ? (it.answer === 0 ? 'صح' : 'خطأ') : it.options[it.answer];
      o += '<tr><td>' + esc(it.stem) + '</td><td><b>' + esc(ans) + '</b></td><td>' + esc(it.knows) + '</td><td>' + it.p + '</td></tr>';
    });
    o += '</tbody></table></article>';
    return o;
  }

  var root = document.getElementById('print-root');
  if (root) root.innerHTML = sheet() + key();

  var b = document.getElementById('print-btn');
  if (b) b.addEventListener('click', function () { window.print(); });
})();
