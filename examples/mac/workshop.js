const teamInput = document.getElementById("teams");
function updateSchedule() {
  const teams = Number(teamInput.value);
  const talk = 4 * teams;
  const questions = 2 * teams;
  const total = 10 + talk + questions;
  const board = document.querySelector(".board");
  board.style.setProperty("--talk", talk);
  board.style.setProperty("--qa", questions);
  board.style.setProperty("--total", total);
  document.getElementById("teamCount").textContent = teams;
  document.getElementById("talk").textContent = talk + "분";
  document.getElementById("questions").textContent = questions + "분";
  document.getElementById("total").textContent = total;
  document.getElementById("endpoint").textContent = total + "분";
  document.getElementById("talkRange").textContent = "5–" + (5 + talk) + "분";
  document.getElementById("qaRange").textContent = (5 + talk) + "–" + (total - 5) + "분";
  document.getElementById("closingRange").textContent = (total - 5) + "–" + total + "분";
  teamInput.setAttribute("aria-valuetext", teams + "팀");
}
teamInput.addEventListener("input", updateSchedule);
updateSchedule();
