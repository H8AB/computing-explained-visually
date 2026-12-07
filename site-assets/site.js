"use strict";
// Language links are ordinary links, so reading works without JavaScript.
// Preserve the visible section when switching languages in the same lesson.
document.querySelectorAll('[data-language]').forEach(link => {
  link.addEventListener('click', () => {
    if (!document.body.dataset.lesson) return;
    const readingLine = document.querySelector('.site-header').getBoundingClientRect().bottom + 40;
    const visible = [...document.querySelectorAll('article section[id], article figure[id]')]
      .filter(el => el.getBoundingClientRect().top <= readingLine).pop();
    if (document.getElementById("notes")?.open) { link.hash = visible?.id || "notes"; } else if (visible) { link.hash = "visual"; }
  });
});
const input = document.getElementById('course-search');
if (input) input.addEventListener('input', () => {
  const query = input.value.trim().toLocaleLowerCase();
  let count = 0;
  document.querySelectorAll('[data-course]').forEach(row => {
    const matches = row.dataset.search.toLocaleLowerCase().includes(query);
    row.hidden = !matches;
    if (matches) count++;
  });
  document.querySelectorAll('.lesson-group, .season-group, .case-group').forEach(group => {
    group.hidden = ![...group.querySelectorAll('[data-course]')].some(row => !row.hidden);
  });
  document.getElementById('search-empty').hidden = count !== 0;
  document.getElementById('search-count').textContent = document.body.dataset.lang === 'zh' ? `找到 ${count} 课` : `${count} lessons found`;
});

const posterDialog=document.getElementById('poster-zoom');
if(posterDialog)document.querySelectorAll('[data-open-poster]').forEach(control=>control.addEventListener('click',event=>{event.preventDefault();posterDialog.showModal();}));
if(location.hash && location.hash!=='#visual'){
  const notes=document.getElementById('notes');
  const target=document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if(notes && target && (target===notes||notes.contains(target))){notes.open=true;target.scrollIntoView();}
}

document.querySelectorAll("[data-open-notes]").forEach(link=>link.addEventListener("click",()=>{document.getElementById("notes").open=true;}));

// A local bookmark only: no account, analytics or network storage.
try {
  const key = 'computing-visually-last-lesson';
  if (document.body.dataset.lesson) {
    localStorage.setItem(key, document.body.dataset.lesson);
  } else {
    const last = localStorage.getItem(key);
    const card = [...document.querySelectorAll('[data-course-id]')].find(el => el.dataset.courseId === last);
    const resume = document.querySelector('.resume-reading');
    const title = card?.querySelector('[data-course-title], h3, h4');
    if (resume && card && title) {
      resume.href = card.href;
      resume.textContent = resume.dataset.resumeLabel + ' · ' + title.textContent;
      resume.hidden = false;
    }
  }
} catch (_) { /* Reading and ordinary links work when storage is unavailable. */ }
