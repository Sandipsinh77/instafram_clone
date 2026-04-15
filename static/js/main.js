/* =============================================
   Pixagram — Main JavaScript
   ============================================= */

// ── Like Toggle (AJAX) ──────────────────────────
async function toggleLike(postId, btn) {
  try {
    const res = await fetch(`/post/${postId}/like`, {
      method: 'POST',
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    });
    const data = await res.json();

    // Update icon
    const icon = btn.querySelector('i');
    if (data.liked) {
      btn.classList.add('liked');
      icon.classList.replace('far', 'fa');
      animateLike(btn);
    } else {
      btn.classList.remove('liked');
      icon.classList.replace('fa', 'far');
    }

    // Update count (all instances of this post on page)
    document.querySelectorAll(`#like-count-${postId}`).forEach(el => {
      el.textContent = data.count;
    });
  } catch (err) {
    console.error('Like toggle failed:', err);
  }
}

function animateLike(btn) {
  btn.style.transform = 'scale(1.4)';
  setTimeout(() => btn.style.transform = '', 250);
}

// ── Image Preview (edit profile) ──────────────────
function previewImage(input) {
  const file = input.files[0];
  if (!file) return;
  const img = document.getElementById('preview-img');
  if (img) {
    img.src = URL.createObjectURL(file);
  }
}

// ── Media Preview (create post) ───────────────────
function previewMedia(input) {
  const file = input.files[0];
  if (!file) return;

  const dropZone   = document.getElementById('dropZone');
  const previewBox = document.getElementById('media-preview');
  const previewImg = document.getElementById('preview-image');
  const previewVid = document.getElementById('preview-video');

  const url = URL.createObjectURL(file);

  if (file.type.startsWith('image/')) {
    previewImg.src = url;
    previewImg.style.display = 'block';
    previewVid.style.display = 'none';
  } else if (file.type.startsWith('video/')) {
    previewVid.src = url;
    previewVid.style.display = 'block';
    previewImg.style.display = 'none';
  }

  dropZone.style.display   = 'none';
  previewBox.style.display = 'block';
}

function clearMedia() {
  const input     = document.getElementById('media');
  const dropZone  = document.getElementById('dropZone');
  const previewBox= document.getElementById('media-preview');

  input.value = '';
  dropZone.style.display   = 'block';
  previewBox.style.display = 'none';
}

// ── Drag & Drop Upload ────────────────────────────
(function initDragDrop() {
  const zone = document.getElementById('dropZone');
  if (!zone) return;

  zone.addEventListener('dragover', e => {
    e.preventDefault();
    zone.style.borderColor = 'var(--accent)';
    zone.style.background  = 'rgba(232,149,109,0.06)';
  });

  zone.addEventListener('dragleave', () => {
    zone.style.borderColor = '';
    zone.style.background  = '';
  });

  zone.addEventListener('drop', e => {
    e.preventDefault();
    zone.style.borderColor = '';
    zone.style.background  = '';
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const input = document.getElementById('media');
    // Create a DataTransfer to assign to file input
    const dt = new DataTransfer();
    dt.items.add(file);
    input.files = dt.files;
    previewMedia(input);
  });

  // Clicking anywhere on zone triggers file input
  zone.addEventListener('click', () => {
    document.getElementById('media').click();
  });
})();

// ── Auto-dismiss Flash Messages ───────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(flash => {
    setTimeout(() => {
      flash.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
      flash.style.opacity    = '0';
      flash.style.transform  = 'translateY(-8px)';
      setTimeout(() => flash.remove(), 400);
    }, 4000);
  });
});

// ── Confirm Delete Forms ──────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Already handled inline with onsubmit="return confirm()"
});

// ── Animate Post Cards on Scroll ─────────────────
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.animationPlayState = 'running';
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.post-card').forEach(card => {
    card.style.animationPlayState = 'paused';
    observer.observe(card);
  });
}
