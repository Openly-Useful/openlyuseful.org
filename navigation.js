// Native disclosure still works when scripts are unavailable.
const menu = document.querySelector("details.compact")
if (menu) {
  menu.addEventListener("keydown", event => {
    if (menu.open && event.key === "Escape") {
      event.preventDefault()
      menu.open = false
      menu.querySelector("summary").focus()
    }
  })
  document.addEventListener("click", event => {
    if (menu.open && (!menu.contains(event.target) || event.target.closest("a"))) {
      menu.open = false
    }
  })
  document.addEventListener("focusin", event => {
    if (menu.open && !menu.contains(event.target)) menu.open = false
  })
  window.addEventListener("pageshow", () => { menu.open = false })
}
