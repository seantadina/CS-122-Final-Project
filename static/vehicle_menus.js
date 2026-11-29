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
            if (Array.isArray(choice)) {
                const [vehicleId, optionText] = choice;
                menu.add(new Option(optionText, vehicleId));
            } else {
                menu.add(new Option(choice, choice));
            }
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
    const configurationMenu = document.querySelector(`[name="vehicle${carNumber}_id"]`);

    yearMenu.addEventListener("change", () => {
        resetMenu(modelMenu, "model");
        resetMenu(configurationMenu, "configuration");
        const year = yearMenu.value;
        if (year) {
            loadMenu(makeMenu, "make", `/makes/${year}`);
        } else {
            resetMenu(makeMenu, "make");
        }
    });

    makeMenu.addEventListener("change", () => {
        resetMenu(configurationMenu, "configuration");
        const make = makeMenu.value;
        if (make) {
            const params = new URLSearchParams({ make });
            loadMenu(modelMenu, "model", `/models/${yearMenu.value}?${params}`);
        } else {
            resetMenu(modelMenu, "model");
        }
    });

    modelMenu.addEventListener("change", () => {
        const model = modelMenu.value;
        if (model) {
            const params = new URLSearchParams({ make: makeMenu.value, model });
            loadMenu(configurationMenu, "configuration", `/configurations/${yearMenu.value}?${params}`);
        } else {
            resetMenu(configurationMenu, "configuration");
        }
    });
}

connectVehicleMenus(1);
connectVehicleMenus(2);
