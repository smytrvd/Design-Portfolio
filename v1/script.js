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

    var columnWidth = (grid.el.clientWidth - GUTTER * (count - 1)) / count;
    var columns = null;
    var heights = null;

    // Items marked data-full span the whole width, so the grid is built as a
    // stack of segments: a block of balanced columns, a full-width item, then a
    // fresh block. Column heights reset after each break, which is what keeps
    // the items following a full-width one aligned along its bottom edge.
    function startBlock() {
      var block = document.createElement('div');
      block.className = 'masonryBlock';
      columns = [];
      heights = [];
      for (var i = 0; i < count; i++) {
        var column = document.createElement('div');
        column.className = 'masonryColumn';
        block.appendChild(column);
        columns.push(column);
        heights.push(0);
      }
      grid.el.appendChild(block);
    }

    grid.items.forEach(function (item) {
      if (item.getAttribute('data-full')) {
        grid.el.appendChild(item);
        columns = null;
        return;
      }
      if (!columns) { startBlock(); }
      var shortest = heights.indexOf(Math.min.apply(null, heights));
      var w = parseFloat(item.getAttribute('data-w')) || 1;
      var h = parseFloat(item.getAttribute('data-h')) || 1;
      columns[shortest].appendChild(item);
      heights[shortest] += columnWidth * (h / w) + GUTTER;
    });
  }

  function layoutAll() {
    grids.forEach(layout);
    // Laying out detaches and re-attaches every item, which pauses any video
    // that was playing. Let the playback code know so it can pick them back up.
    document.dispatchEvent(new CustomEvent('masonry:layout'));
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

/* Video plays continuously on loop. The autoplay and loop attributes do the
   work; this only restarts playback after something interrupts it — laying out
   the masonry detaches every item, which pauses whatever was playing — and
   reveals controls if a browser refuses autoplay outright (iOS in Low Power
   Mode), where the design would otherwise leave an unstartable black box. */
(function () {
  var videos = Array.prototype.slice.call(document.querySelectorAll('video'));

  function attempt(video) {
    // Safari honours the muted *property*; the attribute alone is unreliable
    // once an element has been moved around the DOM, and an unmuted video is
    // refused autoplay outright.
    video.muted = true;
    video.defaultMuted = true;
    var played = video.play();
    if (!played || typeof played.catch !== 'function') { return; }
    played.then(function () {
      video.controls = false;
    }).catch(function () {
      video.controls = true;
    });
  }

  function playAll() {
    videos.forEach(function (video) {
      if (video.paused) { attempt(video); }
    });
  }

  document.addEventListener('masonry:layout', playAll);
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) { playAll(); }
  });
  videos.forEach(function (video) {
    // A loop that ever ends (a stall, a decoder eviction) restarts itself.
    video.addEventListener('pause', function () {
      // If controls are showing, autoplay was refused and the visitor is in
      // charge — restarting here would fight them every time they hit pause.
      if (video.controls) { return; }
      setTimeout(function () { if (video.paused) { attempt(video); } }, 200);
    });
  });

  playAll();
})();
