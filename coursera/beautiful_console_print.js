function analyzeCourse() {
  // Helper: parse "10 min" / "1h 20m" into minutes
  function parseDuration(str) {
    if (!str) return 0;
    let total = 0;
    let hMatch = str.match(/(\d+)\s*h/);
    let mMatch = str.match(/(\d+)\s*m/);
    if (hMatch) total += parseInt(hMatch[1], 10) * 60;
    if (mMatch) total += parseInt(mMatch[1], 10);
    return total;
  }

  // Grab all section containers (accordions)
  let sections = [...document.querySelectorAll(".cds-AccordionRoot-container")];

  let globalData = {};
  let globalTotals = { all: 0, completed: 0 };

  console.log(
    "%c=== Course Progress Summary ===",
    "font-size:16px; font-weight:bold; color:green;"
  );

  sections.forEach((section) => {
    let sectionTitle =
      section.querySelector("h3 .css-695r00")?.textContent.trim() ||
      "Unknown Section";
    let subTitle =
      section.querySelector("h3 .css-6ecy9b")?.textContent.trim() || "";
    let fullTitle = sectionTitle + (subTitle ? ` - ${subTitle}` : "");

    console.log(
      `\n%c${fullTitle}`,
      "font-size:14px; font-weight:bold; color:purple;"
    );

    let items = [...section.querySelectorAll("ul.css-dlhdzr li a")];

    let sectionData = {};
    let sectionTotals = { all: 0, completed: 0 };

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

      if (!sectionData[type])
        sectionData[type] = { total: 0, completed: 0, count: 0, doneCount: 0 };

      sectionData[type].total += dur;
      sectionData[type].count++;
      if (completed) {
        sectionData[type].completed += dur;
        sectionData[type].doneCount++;
      }

      sectionTotals.all += dur;
      if (completed) sectionTotals.completed += dur;

      // update global
      if (!globalData[type])
        globalData[type] = { total: 0, completed: 0, count: 0, doneCount: 0 };
      globalData[type].total += dur;
      globalData[type].count++;
      if (completed) {
        globalData[type].completed += dur;
        globalData[type].doneCount++;
      }
      globalTotals.all += dur;
      if (completed) globalTotals.completed += dur;
    });

    // Print per section
    Object.entries(sectionData).forEach(([type, val]) => {
      console.log(
        `   %c${type}:`,
        "color:blue; font-weight:bold;",
        `Total ${(val.total / 60).toFixed(2)} hrs (${
          val.count
        } items), Completed ${(val.completed / 60).toFixed(2)} hrs (${
          val.doneCount
        } items)`
      );
    });
    console.log(
      `   %cTOTAL:`,
      "color:red; font-weight:bold;",
      `${(sectionTotals.all / 60).toFixed(2)} hrs total, ${(
        sectionTotals.completed / 60
      ).toFixed(2)} hrs completed`
    );
  });

  // Print global totals
  console.log(
    "\n%c=== Overall Course Totals ===",
    "font-size:16px; font-weight:bold; color:green;"
  );
  Object.entries(globalData).forEach(([type, val]) => {
    console.log(
      `%c${type}:`,
      "color:blue; font-weight:bold;",
      `Total ${(val.total / 60).toFixed(2)} hrs (${
        val.count
      } items), Completed ${(val.completed / 60).toFixed(2)} hrs (${
        val.doneCount
      } items)`
    );
  });
  console.log(
    "%cTOTAL:",
    "color:red; font-weight:bold;",
    `${(globalTotals.all / 60).toFixed(2)} hrs total, ${(
      globalTotals.completed / 60
    ).toFixed(2)} hrs completed`
  );
}
