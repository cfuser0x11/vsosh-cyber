"""Собирает статическую версию сайта для GitHub Pages.

Flask на Pages не исполняется, поэтому:
- страницы /, /quiz, /learn рендерятся в HTML;
- проверка ответов вынесена на клиент (gradeLocally), без /api/grade;
- практические стенды (Docker/SSH) на Pages недоступны и ведут в README.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'quiz'))

import app as site  # noqa: E402

OUT = os.path.join(ROOT, '_site')
REPO_URL = 'https://github.com/cfuser0x11/vsosh-cyber'

CLIENT_GRADER = r"""
<script>
function normalizeText(val, cs) {
  var s = (val || '').trim().replace(/\s/g, '');
  return cs ? s : s.toUpperCase();
}
function gradeLocally(qs) {
  var by_topic = {}, details = {}, score = 0, points_earned = 0, points_total = 0, wrong = [];
  qs.forEach(function (q) {
    var t = q.topic, pts = q.points || 1;
    points_total += pts;
    if (!by_topic[t]) by_topic[t] = { ok: 0, total: 0 };
    by_topic[t].total += 1;
    var raw = answers[q.id], ok = false, expected = '', ansStr = '';
    var labels = {}, lmap = {}, rmap = {};
    (q.options || []).forEach(function (o) { labels[o.id] = String(o.label).replace(/<[^>]+>/g, '').trim(); });
    (q.left || []).forEach(function (x) { lmap[x.id] = String(x.label).replace(/<[^>]+>/g, '').trim(); });
    (q.right || []).forEach(function (x) { rmap[x.id] = String(x.label).replace(/<[^>]+>/g, '').trim(); });
    if (q.type === 'checkbox') {
      var ans = Array.isArray(raw) ? raw.slice().sort() : [];
      var exp = (q.answer || []).slice().sort();
      ok = ans.length === exp.length && ans.every(function (v, i) { return v === exp[i]; });
      expected = exp.map(function (x) { return labels[x] || x; }).join(', ');
      ansStr = ans.map(function (x) { return labels[x] || x; }).join(', ') || 'пусто';
    } else if (q.type === 'text') {
      var cs = q.case_sensitive || false;
      ok = normalizeText(typeof raw === 'string' ? raw : '', cs) === normalizeText(q.answer, cs);
      expected = q.answer; ansStr = (typeof raw === 'string' ? raw.trim() : '') || 'пусто';
    } else if (q.type === 'match') {
      var a = (raw && typeof raw === 'object') ? raw : {};
      var keys = Object.keys(q.answer);
      ok = keys.length === Object.keys(a).length && keys.every(function (k) { return a[k] === q.answer[k]; });
      expected = keys.map(function (k) { return (lmap[k] || k) + ' → ' + (rmap[q.answer[k]] || q.answer[k]); }).join(', ');
      ansStr = keys.map(function (k) { return (lmap[k] || k) + ' → ' + (a[k] ? (rmap[a[k]] || a[k]) : '?'); }).join(', ');
    } else {
      ok = raw === q.answer;
      expected = labels[q.answer] || q.answer;
      ansStr = raw ? (labels[raw] || raw) : 'пусто';
    }
    if (ok) { score++; points_earned += pts; by_topic[t].ok++; }
    else wrong.push({ year: q.year, topic: t, source: q.source, user: ansStr, expected: expected });
    details[q.id] = { ok: ok, expected: expected };
  });
  Object.keys(by_topic).forEach(function (t) {
    var st = by_topic[t];
    st.pct = st.total ? Math.round(100 * st.ok / st.total) : 0;
  });
  var lines = ['Результат теста (год: ' + currentYear + ', тема: ' + currentTopic + '): ' +
    score + '/' + qs.length + ' (' + points_earned + '/' + points_total + ' б.)'];
  Object.keys(by_topic).forEach(function (t) {
    var st = by_topic[t];
    lines.push('- ' + t + ': ' + st.ok + '/' + st.total + ' (' + st.pct + '%)');
  });
  if (wrong.length) {
    lines.push('');
    lines.push('Ошибки:');
    wrong.forEach(function (w) {
      lines.push('* [' + w.year + ' | ' + w.topic + ' | ' + w.source + '] ответ: ' + w.user + ' (верно: ' + w.expected + ')');
    });
  }
  return {
    summary: {
      score: score, total: qs.length,
      pct: qs.length ? Math.round(100 * score / qs.length) : 0,
      points_earned: points_earned, points_total: points_total,
      by_topic: by_topic, report_text: lines.join('\n')
    },
    details: details
  };
}
function finishTest() {
  var qs = getFiltered();
  gradedResult = gradeLocally(qs);
  var s = gradedResult.summary;
  var rows = Object.keys(s.by_topic).map(function (t) {
    var st = s.by_topic[t];
    return '<tr><td>' + t + '</td><td>' + st.ok + ' / ' + st.total + '</td><td>' + st.pct + '%</td></tr>';
  }).join('');
  var box = document.getElementById('summaryBox');
  box.style.display = 'block';
  box.innerHTML =
    '<h2>Результат: ' + s.score + ' / ' + s.total + ' (' + s.pct + '%) &bull; Баллы: ' +
    s.points_earned + ' / ' + s.points_total + '</h2>' +
    '<table><tr><th>Тема</th><th>Верно</th><th>Процент</th></tr>' + rows + '</table>' +
    '<button class="btn-primary" type="button" onclick="copyReport()">Скопировать отчёт об ошибках</button>' +
    '<span id="copiedMsg" style="color:var(--green); margin-left:10px; font-size:13.5px;"></span>';
  render();
  var btn = document.getElementById('checkBtn');
  if (btn) { btn.textContent = 'Скрыть'; btn.onclick = hideResults; }
}
</script>
"""

BANNER = (
    '<div class="static-note" style="max-width:1200px;margin:16px auto 0;padding:10px 16px;'
    'border:1px solid rgba(245,184,75,0.5);border-radius:10px;background:rgba(245,184,75,0.12);'
    'font-size:13.5px;color:#E6E8EC;">'
    'Это статическая версия для GitHub Pages: доступны тесты и обучение. '
    'Практические стенды (Docker/SSH) запускаются только self-host — '
    '<a href="' + REPO_URL + '#http-стенды" style="color:#947BFF;">инструкция в README</a>.'
    '</div>'
)


def postprocess(html, page):
    html = html.replace('href="/quiz?', 'href="quiz.html?')
    html = html.replace('href="/quiz"', 'href="quiz.html"')
    html = html.replace('href="/learn"', 'href="learn.html"')
    html = html.replace('href="/"', 'href="index.html"')
    html = html.replace('href="/edu.png"', 'href="edu.png"')
    html = html.replace('src="/edu.png"', 'src="edu.png"')
    html = html.replace("'/quiz?'", "'quiz.html?'")
    html = html.replace('href="${l.endpoint}"', 'href="%s#http-стенды"' % REPO_URL)
    if page == 'home':
        html = html.replace('const STATIC_MODE = false;', 'const STATIC_MODE = true;')
        html = html.replace('</header>', '</header>\n' + BANNER, 1)
    if page == 'quiz':
        html = html.replace('</body>', CLIENT_GRADER + '\n</body>', 1)
    return html


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    client = site.app.test_client()
    for filename, route, page in [
        ('index.html', '/', 'home'),
        ('quiz.html', '/quiz', 'quiz'),
        ('learn.html', '/learn', 'learn'),
    ]:
        resp = client.get(route)
        if resp.status_code != 200:
            raise SystemExit('%s -> HTTP %s' % (route, resp.status_code))
        html = postprocess(resp.data.decode('utf-8'), page)
        with open(os.path.join(OUT, filename), 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)
        print('wrote', filename)

    shutil.copyfile(os.path.join(ROOT, 'quiz', 'edu.png'), os.path.join(OUT, 'edu.png'))
    print('wrote edu.png')
    print('static site ready:', os.path.basename(OUT))


if __name__ == '__main__':
    main()
