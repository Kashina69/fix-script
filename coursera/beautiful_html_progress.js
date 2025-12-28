function injectCourseProgress() {
  function parseDuration(str) {
    if (!str) return 0;
    let total = 0;
    let hMatch = str.match(/(\d+)\s*h/);
    let mMatch = str.match(/(\d+)\s*m/);
    if (hMatch) total += parseInt(hMatch[1], 10) * 60;
    if (mMatch) total += parseInt(mMatch[1], 10);
    return total;
  }

  // Create a styled progress bar
  function createProgressBar(label, completed, total, color) {
    let percent = total ? Math.round((completed / total) * 100) : 0;
    let wrapper = document.createElement("div");
    wrapper.style.cssText =
      "margin:6px 0;font-size:13px;font-family:sans-serif;";

    wrapper.innerHTML = `
        <div style="margin-bottom:2px;font-weight:bold;">${label}: ${percent}% 
          <span style="font-weight:normal;color:#555;">
            (${(completed / 60).toFixed(2)}h / ${(total / 60).toFixed(2)}h)
          </span>
        </div>
        <div style="background:#eee;border-radius:6px;overflow:hidden;height:12px;">
          <div style="width:${percent}%;background:${color};height:100%;transition:width .3s;"></div>
        </div>
      `;
    return wrapper;
  }

  // Find all sections
  let sections = [...document.querySelectorAll(".cds-AccordionRoot-container")];

  sections.forEach((section) => {
    let titleNode = section.querySelector("h3");
    if (!titleNode) return;

    let items = [...section.querySelectorAll("ul.css-dlhdzr li a")];

    let totals = {
      video: { total: 0, completed: 0 },
      all: { total: 0, completed: 0 },
    };

    items.forEach((a) => {
      let typeEl = a.querySelector(".css-1rhvk9j");
      let type = typeEl ? typeEl.childNodes[0].textContent.trim() : "Other";
      let durEl = typeEl
        ? typeEl.querySelector("span[aria-hidden='true']")
        : null;
      let dur = durEl ? parseDuration(durEl.textContent.trim()) : 0;
      let completed = !!a.querySelector(
        "[data-testid='learn-item-success-icon']"
      );

      // All items
      totals.all.total += dur;
      if (completed) totals.all.completed += dur;

      // Only videos
      if (/video/i.test(type)) {
        totals.video.total += dur;
        if (completed) totals.video.completed += dur;
      }
    });

    // Build container
    let progressContainer = document.createElement("div");
    progressContainer.style.cssText =
      "margin:8px 0 12px;padding:10px;border:1px solid #ddd;border-radius:8px;background:#fafafa;";

    progressContainer.appendChild(
      createProgressBar(
        "🎬 Video Progress",
        totals.video.completed,
        totals.video.total,
        "#4caf50"
      )
    );
    progressContainer.appendChild(
      createProgressBar(
        "📚 Overall Progress",
        totals.all.completed,
        totals.all.total,
        "#2196f3"
      )
    );

    // Inject below section title
    titleNode.insertAdjacentElement("afterend", progressContainer);
  });

  console.log(
    "%cProgress bars injected successfully!",
    "color:green;font-weight:bold;"
  );
}
