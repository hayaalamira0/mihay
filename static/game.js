let pair = [], score = 0, streak = 0, locked = false, best = 0;
try { best = Number(localStorage.getItem('tz-best')) || 0; } catch (e) {}
const $ = id => document.getElementById(id);
$('best').textContent = best;

async function load() {
  locked = false;
  $('next').hidden = true;
  $('msg').textContent = 'اختاري الجهاز الأغلى';
  ['A', 'B'].forEach(k => $('pick' + k).className = 'pick');
  const res = await fetch('/api/pair');
  pair = await res.json();
  ['A', 'B'].forEach((k, i) => {
    $('pick' + k).innerHTML =
      `<strong>${pair[i].name}</strong><small>${pair[i].brand}</small><em class="price" hidden>$${pair[i].price}</em>`;
  });
}

function choose(i) {
  if (locked) return;
  locked = true;
  const right = pair[i].price > pair[1 - i].price;
  document.querySelectorAll('.price').forEach(p => p.hidden = false);
  $('pick' + 'AB'[i]).classList.add(right ? 'win' : 'lose');
  if (right) {
    score += 10; streak++;
    $('msg').textContent = 'صح! 🎉 +10 نقاط';
  } else {
    $('msg').textContent = 'غلط 😅 انتهت السلسلة، ابدأي من جديد';
    score = 0; streak = 0;
  }
  if (score > best) {
    best = score;
    try { localStorage.setItem('tz-best', best); } catch (e) {}
  }
  $('score').textContent = score;
  $('streak').textContent = streak;
  $('best').textContent = best;
  $('next').hidden = false;
}

$('pickA').addEventListener('click', () => choose(0));
$('pickB').addEventListener('click', () => choose(1));
$('next').addEventListener('click', load);
load();