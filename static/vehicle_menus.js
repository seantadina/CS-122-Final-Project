function resetMenu(menu, name) {
    const placeholder = new Option(`Select ${name}`, "");
    menu.replaceChildren(placeholder);
    menu.disabled = true;
    return placeholder;
}

async function loadMenu(menu, name, url) {
    const placeholder = resetMenu(menu, name);
    placeholder.text = `Loading ${name}s...`;

    try {
        const response = await fetch(url);
        if (!response.ok) {
            throw new Error(`Could not load ${name}s`);
        }
        const choices = await response.json();

        // A new selection may have reset this menu while it was loading.
        if (menu.options[0] !== placeholder) {
            return;
        }

        placeholder.text = choices.length ? `Select ${name}` : `No ${name}s available`;
        for (const choice of choices) {
            menu.add(new Option(choice, choice));
        }
        menu.disabled = choices.length === 0;
    } catch {
        placeholder.text = `Could not load ${name}s`;
    }
}

function connectVehicleMenus(carNumber) {
    const yearMenu = document.querySelector(`[name="year${carNumber}"]`);
    const makeMenu = document.querySelector(`[name="make${carNumber}"]`);
    const modelMenu = document.querySelector(`[name="model${carNumber}"]`);

    yearMenu.addEventListener("change", () => {
        resetMenu(modelMenu, "model");
        const year = yearMenu.value;
        if (year) {
            loadMenu(makeMenu, "make", `/makes/${year}`);
        } else {
            resetMenu(makeMenu, "make");
        }
    });

    makeMenu.addEventListener("change", () => {
        const make = makeMenu.value;
        if (make) {
            const params = new URLSearchParams({ make });
            loadMenu(modelMenu, "model", `/models/${yearMenu.value}?${params}`);
        } else {
            resetMenu(modelMenu, "model");
        }
    });
}

connectVehicleMenus(1);
connectVehicleMenus(2);
