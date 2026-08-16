/* Masonry layout for project attachments.
   Stands in for the `masonic` React component the Next.js version used, with the
   same settings: 360px target column width, 24px gutter, 2 columns maximum.
   Items are placed into whichever column is shortest, in order.
   Without this script the grid stays a single ordered column, which is fine. */
(function () {
  var COLUMN_WIDTH = 360;
  var GUTTER = 24;
  var MAX_COLUMNS = 2;

  var grids = Array.prototype.map.call(
    document.querySelectorAll('.masonry'),
    function (el) {
      return { el: el, items: Array.prototype.slice.call(el.children), columns: 0 };
    }
  );

  function columnCount(width) {
    var fits = Math.floor((width + GUTTER) / (COLUMN_WIDTH + GUTTER));
    return Math.max(1, Math.min(MAX_COLUMNS, fits));
  }

  function layout(grid) {
    var count = columnCount(grid.el.clientWidth);
    if (count === grid.columns) return;
    grid.columns = count;
    grid.el.classList.toggle('cols-2', count > 1);

    while (grid.el.firstChild) {
      grid.el.removeChild(grid.el.firstChild);
    }

    if (count === 1) {
      grid.items.forEach(function (item) {
        grid.el.appendChild(item);
      });
      return;
    }

    var columns = [];
    var heights = [];
    for (var i = 0; i < count; i++) {
      var column = document.createElement('div');
      column.className = 'masonryColumn';
      grid.el.appendChild(column);
      columns.push(column);
      heights.push(0);
    }

    var columnWidth = (grid.el.clientWidth - GUTTER * (count - 1)) / count;

    grid.items.forEach(function (item) {
      var shortest = heights.indexOf(Math.min.apply(null, heights));
      var w = parseFloat(item.getAttribute('data-w')) || 1;
      var h = parseFloat(item.getAttribute('data-h')) || 1;
      columns[shortest].appendChild(item);
      heights[shortest] += columnWidth * (h / w) + GUTTER;
    });
  }

  function layoutAll() {
    grids.forEach(layout);
  }

  // Observe the containers themselves: the box can change width without a window
  // resize. Relaying out is a no-op unless the column count actually changed, so
  // listening on the window as well costs nothing and covers the odd browser that
  // throttles observer callbacks.
  if (typeof ResizeObserver === 'function') {
    var observer = new ResizeObserver(layoutAll);
    grids.forEach(function (grid) {
      observer.observe(grid.el);
    });
  }

  var pending;
  window.addEventListener('resize', function () {
    clearTimeout(pending);
    pending = setTimeout(layoutAll, 100);
  });

  layoutAll();
})();

/* iOS Safari refuses to autoplay video in Low Power Mode, and can decline when
   several videos compete for playback. The design has no player controls, so a
   refused video is just a black box the visitor cannot start. Reveal controls
   only on the ones that actually failed, leaving autoplaying video untouched. */
(function () {
  var videos = Array.prototype.slice.call(document.querySelectorAll('video'));

  function attempt(video) {
    var played = video.play();
    if (!played || typeof played.catch !== 'function') { return; }
    played.then(function () {
      video.dataset.autoplayed = '1';
      video.controls = false;
    }).catch(function () {
      video.controls = true;
    });
  }

  videos.forEach(attempt);

  // A page opened in a background tab has autoplay refused as well, so retry
  // once it is really on screen. Videos that already autoplayed are left alone,
  // so a visitor who deliberately paused one is not overridden.
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { return; }
    videos.forEach(function (video) {
      if (video.paused && !video.dataset.autoplayed) { attempt(video); }
    });
  });
})();
