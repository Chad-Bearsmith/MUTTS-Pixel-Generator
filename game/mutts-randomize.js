/* Use the compiled Unity editor's dropdowns and fixed-color buttons. */
(() => {
  'use strict';

  const visibleLayers = new Set([
    'Body', 'Head', 'Ears', 'Eyes', 'Mask', 'Hair', 'Armor', 'Helmet',
    'Weapon', 'Firearm', 'Shield', 'Cape', 'Back',
  ]);
  const randomIndex = count => Math.floor(Math.random() * count);
  const retiredOptions = [
    ['Armor', 'mutts_armor_map', [
      ['Farmer Clothes', 'Farmer'], ['Guardian Tunic', 'Guardian'],
      ['Ninja Tunic', 'Ninja'], ['Pilot Armor', 'Pilot'],
      ['Santa Helper Tunic', 'Santa Helper'], ['Santa Tunic', 'Santa'],
    ]],
    ['Helmet', 'mutts_helmet_map', [
      ['Guardian Helmet', 'Guardian'], ['Ninja Mask', 'Ninja'], ['Pilot Helment', 'Pilot'],
    ]],
  ];
  let submit = () => {};

  function word(module, pointer, offset = 0) {
    const heap = module.HEAPU32;
    const address = pointer + offset;
    if (!pointer || address % 4 || address < 0 || address >= heap.byteLength) {
      throw Error('Unity editor control is unavailable.');
    }
    return heap[address / 4];
  }

  function text(module, pointer) {
    const size = word(module, pointer, 8);
    const heap = module.HEAPU16;
    const start = (pointer + 12) / 2;
    if (size > 32 || start + size > heap.length) throw Error('Invalid Unity control name.');
    return String.fromCharCode(...heap.subarray(start, start + size));
  }

  function controlsFor(module, editor) {
    // Layout from the pinned IL2CPP build. List<T> stores its array and count
    // at +8 and +12. Array length is at +12 and elements start at +16.
    const list = word(module, editor, 16); // CharacterEditor.Layers
    const items = word(module, list, 8);
    const count = word(module, list, 12);
    if (count > word(module, items, 12)) throw Error('Invalid Unity layer list.');
    const controls = new Map();
    for (let i = 0; i < count; ++i) {
      const layer = word(module, items, 16 + i * 4);
      const label = text(module, word(module, layer, 8)); // LayerEditor.Name
      controls.set(label, { row: layer, controls: word(module, layer, 12) });
    }
    if ([...visibleLayers].some(label => !controls.has(label))) throw Error('Unity editor layers are unavailable.');
    return controls;
  }

  function consolidateOptions(module, layers) {
    const a = module.asm;
    for (const [label, exportName, aliases] of retiredOptions) {
      const map = a[exportName];
      if (!map) throw Error('Unity item index mapping is unavailable.');
      if (map.value) continue;
      const {controls} = layers.get(label);
      const dropdown = word(module, controls, 20);
      const changedEvent = word(module, dropdown, 204); // Dropdown.onValueChanged
      const options = a.mutts_get_options(dropdown, 0);
      const array = word(module, options, 8);
      const count = word(module, options, 12);
      if (!changedEvent || count > word(module, array, 12) || a.mutts_dropdown_value(dropdown, 0) !== 0) {
        throw Error('Unexpected Unity item catalog state.');
      }
      const items = Array.from({length: count}, (_, i) => word(module, array, 16 + i * 4));
      const names = items.map(item => text(module, word(module, item, 8)));
      if (aliases.some(pair => pair.some(name => names.filter(entry => entry === name).length !== 1))) {
        throw Error('Unexpected Unity item catalog.');
      }
      const removed = new Set(aliases.map(([name]) => names.indexOf(name)));
      const kept = items.map((_, i) => i).filter(i => !removed.has(i));
      const address = module._malloc(4 * (2 + kept.length));
      if (!address) throw Error('Could not initialize the Unity item index mapping.');
      const heap = module.HEAPU32;
      heap.set([changedEvent, kept.length, ...kept], address / 4);
      // Compact the existing managed list before the dropdown opens. The
      // builder still uses its original item IDs, resolved by this table.
      const first = (array + 16) / 4;
      heap.set(kept.map(i => items[i]), first);
      heap.fill(0, first + kept.length, first + count);
      heap[(options + 12) / 4] = kept.length;
      heap[(options + 16) / 4]++;
      map.value = address;
    }
  }

  function buildPlan(module, editor) {
    const asm = module.asm;
    const plan = [];
    // Unity treats melee weapons and firearms as mutually exclusive.
    const weaponLayer = randomIndex(2) === 0 ? 'Weapon' : 'Firearm';
    for (const [label, {controls}] of controlsFor(module, editor)) {
      if (!visibleLayers.has(label)) continue;
      const dropdown = word(module, controls, 20); // LayerControls.Dropdown
      const options = asm.mutts_get_options(dropdown, 0);
      const optionCount = word(module, options, 12);
      const swatches = asm.mutts_get_swatches(controls);
      const swatchCount = word(module, swatches, 12);
      if (!optionCount || !swatchCount) throw Error('Unity item options or swatches are unavailable.');
      const weapon = label === 'Weapon' || label === 'Firearm';
      // Index zero is Empty for both weapon dropdowns. Clear the other slot
      // first, then roll the active slot from its actual list, including Empty.
      const index = weapon && label !== weaponLayer ? 0 : randomIndex(optionCount);
      const swatch = word(module, swatches, 16 + 4 * randomIndex(swatchCount));
      if (!swatch) throw Error('Unity color button is unavailable.');
      plan.push({ label, dropdown, index, swatch });
    }

    return plan;
  }

  function randomize(module) {
    const asm = module.asm;
    const editor = asm.mutts_editor.value >>> 0;
    const plan = buildPlan(module, editor);
    const weapon = plan.find(entry => (entry.label === 'Weapon' || entry.label === 'Firearm') && entry.index);
    asm.mutts_batch.value = 1;
    try {
      for (const {dropdown, index, label} of plan) {
        asm.mutts_hide_options(dropdown, 0);
        const weaponSlot = label === 'Weapon' || label === 'Firearm';
        asm.mutts_select_item(dropdown, weaponSlot ? 0 : index, 0);
      }
      if (weapon) asm.mutts_select_item(weapon.dropdown, weapon.index, 0);
      for (const {swatch} of plan) asm.mutts_press_swatch(swatch, 0);
    } finally {
      asm.mutts_batch.value = 0;
      asm.mutts_rebuild(editor, 0);
    }
  }

  function startupOptions(module, layers) {
    return [...layers.values()].map(({row, controls}) => {
      const dropdown = word(module, controls, 20);
      return {
        row, controls, dropdown,
        option: module.asm.mutts_dropdown_value(dropdown, 0),
        index: word(module, row, 16) | 0,
        hidden: word(module, row, 36) & 0xff, // LayerEditor.Hidden
        color: module.HEAPF32.slice((row + 40) / 4, (row + 56) / 4),
      };
    });
  }

  function reset(module, defaults) {
    const a = module.asm;
    const rgba = module._malloc(16);
    if (!rgba) throw Error('Could not restore Unity colors.');
    a.mutts_batch.value = 1;
    try {
      for (const {dropdown, option} of defaults) {
        a.mutts_hide_options(dropdown, 0);
        a.mutts_select_item(dropdown, option, 0);
      }
      for (const {row, controls, index, hidden, color} of defaults) {
        // Arms starts with an unset layer index even though its dropdown
        // displays index zero. Preserve both values from Unity's startup.
        if ((word(module, row, 16) | 0) !== index) a.mutts_layer_index(row, index, 0);
        if ((word(module, row, 36) & 0xff) !== hidden) {
          const hide = word(module, controls, 24); // LayerControls.Hide button
          a.mutts_invoke(a.mutts_button_event(hide, 0), 0);
        }
        module.HEAPF32.set(color, rgba / 4);
        a.mutts_fixed_color(controls, rgba, 0);
      }
    } finally {
      module._free(rgba);
      a.mutts_batch.value = 0;
      a.mutts_rebuild(a.mutts_editor.value, 0);
    }
  }

  function managedString(module, value) {
    const string = module.asm.mutts_alloc_string(value.length, 0);
    for (let i = 0; i < value.length; i++) module.HEAPU16[(string + 12) / 2 + i] = value.charCodeAt(i);
    return string;
  }

  // Order also defines the rows of the original Canvas / Panel / Controls legend.
  const shortcuts = [
    ['i', 'Idle'], ['r', 'Ready'], ['ArrowLeft', 'Move Left', 'Left'],
    ['ArrowRight', 'Move Right', 'Right'], ['Shift', 'Run', 'Shift+Move'],
    ['ArrowUp', 'Jump', 'Up'], ['ArrowDown', 'Crouch', 'Down'], ['n', 'Roll'],
    ['c', 'Climb'], ['p', 'Push'], ['j', 'Jab'], ['s', 'Slash'], ['o', 'Bow Shot'],
    ['f', 'Fire'], ['q', 'Power Fire'], ['b', 'Block'], ['d', 'Die'],
    ['l', 'Blink'], ['h', 'Hit'], ['e', 'Heal'],
  ];
  const directionalBits = {ArrowUp: 26, ArrowDown: 27, ArrowRight: 28, ArrowLeft: 29, Shift: 30};
  const shortcutKeys = new Set(shortcuts.map(([key]) => key));
  const caption = ([key, name, label]) => name + ' [' + (label || key.toUpperCase()) + ']';

  function createLegend(module, rect, textType, coordinates) {
    const a = module.asm;
    const object = a.mutts_game_object(rect, 0);
    const original = a.mutts_component(object, textType, 0);
    a.mutts_set_active(object, 1, 0);
    if (!original) throw Error('Unity shortcut legend was not found.');
    // Retain the original legend, font and rect. Give each line its own row so
    // that its pointer target stays aligned independently of font metrics.
    a.mutts_set_text(original, managedString(module, ''), 0);
    const setPair = (method, row, x, y) => {
      module.HEAPF32.set([x, y], coordinates / 4);
      method(row, coordinates, 0);
    };
    let template = original;
    shortcuts.forEach((entry, i) => {
      const label = a.mutts_instantiate(template, rect, 0, 0);
      template = label; // clone a leaf, never the parent containing existing rows
      const row = a.mutts_transform(label, 0);
      setPair(a.mutts_anchor_min, row, 0, 1 - (i + 1) / shortcuts.length);
      setPair(a.mutts_anchor_max, row, 1, 1 - i / shortcuts.length);
      setPair(a.mutts_rect_size, row, 0, 0);
      setPair(a.mutts_set_position, row, 0, 0);
      a.mutts_text_alignment(label, 5, 0); // TextAnchor.MiddleRight
      a.mutts_text_size(label, 25, 0);
      a.mutts_set_text(label, managedString(module, caption(entry)), 0);
    });
    return object;
  }

  function connectShortcuts(module, legend, canvas, focusPreview) {
    const a = module.asm;
    const character = word(module, word(module, a.mutts_editor.value, 20), 12);
    const animator = word(module, character, 16);
    const controls = a.mutts_character_controls.value;
    if (!controls || word(module, controls, 12) !== character) throw Error('Unity preview character was not found.');
    a.mutts_enable_behaviour(animator, 1, 0);
    a.mutts_enable_behaviour(word(module, word(module, character, 24), 16), 1, 0);
    const controller = word(module, controls, 16);
    const root = a.mutts_transform(character, 0);
    const camera = a.mutts_main_camera(0);
    const world = module._malloc(24);
    if (!world || !camera) throw Error('Unity preview anchor is unavailable.');
    const screen = world + 12;
    a.mutts_position(world, root, 0);
    const spawn = module.HEAPF32.slice(world / 4, world / 4 + 3);
    // Convert 68 design pixels on each side of the shadow into world units.
    a.mutts_project(screen, camera, world, 0);
    const center = module.HEAPF32[screen / 4];
    const groundY = module.HEAPF32[screen / 4 + 1] / canvas.height;
    module.HEAPF32[world / 4]++;
    a.mutts_project(screen, camera, world, 0);
    const pixelsPerUnit = module.HEAPF32[screen / 4] - center;
    if (!(pixelsPerUnit > 0)) throw Error('Unity preview scale is unavailable.');
    const travel = (68 / 600) * canvas.height / (pixelsPerUnit * 16 / 15);
    a.mutts_left_limit.value = spawn[0] - travel;
    a.mutts_right_limit.value = spawn[0] + travel;
    // Keep the top of a tall outfit visible even at the native jump apex.
    window.MUTTSSpriteAtlas.trackHeight(() => {
      a.mutts_position(world, root, 0);
      a.mutts_project(screen, camera, world, 0);
      const rise = module.HEAPF32[screen / 4 + 1] - groundY * canvas.height;
      return rise > 0 ? Math.min(0.6 * rise, canvas.height * 0.22) - rise : 0;
    });
    const hash = name => a.mutts_animator_hash(managedString(module, 'Fx Layer.' + name), 0);
    const heal = hash('Heal'), fxIdle = hash('Idle');
    const sources = new Map();
    function press(source, key) {
      if (!shortcutKeys.has(key) || sources.has(source)) return;
      const alreadyHeld = [...sources.values()].includes(key);
      sources.set(source, key);
      if (alreadyHeld) return;
      if (key === 'e') {
        a.mutts_animator_play(animator, heal, 1, 0, 0);
      } else {
        const mask = 1 << (directionalBits[key] ?? key.charCodeAt(0) - 97);
        a.mutts_keys_held.value |= mask;
        a.mutts_keys_down.value |= mask;
      }
    }
    function release(source, cancelled = false) {
      const key = sources.get(source);
      if (!sources.delete(source) || key === 'e' || [...sources.values()].includes(key)) return;
      const mask = 1 << (directionalBits[key] ?? key.charCodeAt(0) - 97);
      a.mutts_keys_held.value &= ~mask;
      if (cancelled) a.mutts_keys_down.value &= ~mask;
      else a.mutts_keys_up.value |= mask;
    }
    function clear() {
      sources.clear();
      a.mutts_keys_held.value = a.mutts_keys_down.value = a.mutts_keys_up.value = 0;
    }
    function resetPreview() {
      clear();
      module.HEAPF32.set(spawn, world / 4);
      a.mutts_world_position(root, world, 0);
      module.HEAPF32.set([0, 0], screen / 4);
      a.mutts_velocity(word(module, controller, 44), screen, 0);
      a.mutts_face(controller, 1, 0);
      a.mutts_character_idle(word(module, controls, 20), 0);
      a.mutts_animator_play(animator, fxIdle, 1, 0, 0);
    }

    const panel = document.getElementById('preview-shortcuts');
    const compact = window.matchMedia('(max-width: 700px), (pointer: coarse) and (max-height: 450px)');
    const showLegend = () => a.mutts_set_active(legend, Number(!compact.matches), 0);
    showLegend();
    compact.addEventListener('change', showLegend);
    for (const entry of shortcuts) {
      const key = entry[0], button = document.createElement('button');
      button.type = 'button';
      button.textContent = caption(entry);
      button.addEventListener('pointerdown', event => {
        if (event.button !== 0) return;
        event.preventDefault();
        focusPreview();
        button.setPointerCapture(event.pointerId);
        press(event.pointerId, key);
      });
      button.addEventListener('pointerup', event => release(event.pointerId));
      button.addEventListener('lostpointercapture', event => release(event.pointerId, true));
      button.addEventListener('pointercancel', event => release(event.pointerId, true));
      button.addEventListener('keydown', event => {
        if (event.key === ' ' || event.key === 'Enter') {
          event.preventDefault();
          event.stopPropagation();
          press(button, key);
        }
      });
      button.addEventListener('keyup', event => {
        if (event.key === ' ' || event.key === 'Enter') {
          event.preventDefault();
          event.stopPropagation();
          release(button);
        }
      });
      button.addEventListener('blur', () => release(button, true));
      button.addEventListener('click', event => {
        if (event.detail === 0 && !sources.has(button)) {
          press(button, key);
          release(button);
        }
      });
      panel.appendChild(button);
    }
    window.addEventListener('blur', clear);
    canvas.addEventListener('blur', clear);
    document.addEventListener('visibilitychange', () => { if (document.hidden) clear(); });
    return {press, release, clear, resetPreview};
  }

  function createButtons(module, layers) {
    const a = module.asm;
    const {controls} = layers.get('Cape');
    const dropdown = word(module, controls, 20);
    // The Cape dropdown lives at Canvas / Panel / Grid / Cape / Dropdown.
    // The sibling preview panel holds the original Export button (Save).
    let root = a.mutts_transform(dropdown, 0);
    for (let i = 0; i < 4 && root; ++i) root = a.mutts_parent(root, 0);
    if (!root || text(module, a.mutts_name(root, 0)) !== 'Canvas') throw Error('Unity canvas was not found.');
    const panel = a.mutts_child(root, 2, 0);
    let save = 0, presets = 0, legend = 0;
    for (let i = 0, count = a.mutts_child_count(panel, 0); i < count; ++i) {
      const child = a.mutts_child(panel, i, 0);
      const name = text(module, a.mutts_name(child, 0));
      if (name === 'Controls') legend = child;
      if (name === 'Save') save = child;
      if (name === 'Presets') presets = child;
    }
    if (!legend) throw Error('Unity shortcut panel was not found.');
    if (!save) throw Error('Unity Export was not found.');
    if (presets) {
      const grid = a.mutts_game_object(presets, 0);
      // Destroy is deferred by Unity. Disable input and rendering immediately.
      a.mutts_set_active(grid, 0, 0);
      a.mutts_destroy(grid, 0);
    }

    const labelType = a.mutts_type(a.mutts_caption(dropdown, 0), 0);
    const originalLabel = a.mutts_component(a.mutts_game_object(a.mutts_child(save, 0, 0), 0), labelType, 0);
    if (!originalLabel || text(module, a.mutts_get_text(originalLabel, 0)) !== 'Export') {
      throw Error('Invalid Unity Export label.');
    }
    const swatch = word(module, a.mutts_get_swatches(controls), 16);
    const buttonType = a.mutts_type(swatch, 0);
    const original = a.mutts_component(a.mutts_game_object(save, 0), buttonType, 0);
    if (!original) throw Error('Unity Export button is unavailable.');
    a.mutts_export_button.value = original;
    const coordinates = module._malloc(8);
    if (!coordinates) throw Error('Could not initialize the Unity action buttons.');
    try {
      const actions = [['Randomize', 2], ['Reset', 3], ['Export Animation', 0]];
      const buttons = actions.map(([caption, steps]) => {
        const button = a.mutts_instantiate(original, panel, 0, 0);
        if (!button) throw Error('Could not clone the Unity Export button.');
        const rect = a.mutts_transform(button, 0);
        a.mutts_get_position(coordinates, save, 0);
        // The original is 64 Unity units tall. Leave an 8-unit gap.
        module.HEAPF32[coordinates / 4 + 1] += 72 * steps;
        a.mutts_set_position(rect, coordinates, 0);
        const child = a.mutts_child(rect, 0, 0);
        const label = a.mutts_component(a.mutts_game_object(child, 0), labelType, 0);
        a.mutts_set_text(label, managedString(module, caption), 0);
        return button;
      });
      a.mutts_get_position(coordinates, save, 0);
      module.HEAPF32[coordinates / 4 + 1] += 72;
      a.mutts_set_position(save, coordinates, 0);
      return [...buttons, createLegend(module, legend, labelType, coordinates)];
    } finally {
      module._free(coordinates);
    }
  }

  async function connect(module) {
    const a = module.asm;
    const canvas = document.getElementById('unity-canvas');
    if (!canvas || !a.mutts_random_button || !a.mutts_reset_button || !a.mutts_export_button ||
        !a.mutts_export_pending || typeof window.MUTTSExport?.download !== 'function') {
      throw Error('Unity editor controls are unavailable.');
    }
    while (!a.mutts_editor.value || !window.MUTTSSpriteAtlas.idleFrame()) {
      await new Promise(resolve => requestAnimationFrame(resolve));
    }
    const layers = controlsFor(module, a.mutts_editor.value);
    consolidateOptions(module, layers);
    const defaults = startupOptions(module, layers);
    const [randomButton, resetButton, atlasButton, legend] = createButtons(module, layers);
    a.mutts_random_button.value = randomButton;
    a.mutts_reset_button.value = resetButton;
    a.mutts_atlas_button.value = atlasButton;
    const randomObject = a.mutts_game_object(randomButton, 0);
    const resetObject = a.mutts_game_object(resetButton, 0);
    const exportButton = a.mutts_export_button.value;
    const exportObject = a.mutts_game_object(exportButton, 0);
    const buttons = [resetButton, randomButton, exportButton, atlasButton];
    const objects = [resetObject, randomObject, exportObject, a.mutts_game_object(atlasButton, 0)];
    const focusButton = object => {
      const events = a.mutts_event_system(0);
      if (events) a.mutts_set_selected(events, object, 0);
    };
    canvas.addEventListener('focus', () => {
      if (canvas.matches(':focus-visible')) focusButton(randomObject);
    });
    const focusPreview = () => {
      canvas.focus({preventScroll: true});
      focusButton(0);
    };
    const input = connectShortcuts(module, legend, canvas, focusPreview);
    let previewFocused = true;
    canvas.addEventListener('pointerdown', event => {
      const rect = canvas.getBoundingClientRect();
      const x = (event.clientX - rect.left) * 960 / rect.width;
      const y = (event.clientY - rect.top) * 600 / rect.height;
      previewFocused = x >= 135 && x <= 345 && y >= 48 && y < 366;
      if (previewFocused) focusPreview();
      else input.clear();
    });
    submit = (key, pressed = true, source = key) => {
      if (!pressed) { input.release(source); return true; }
      const events = a.mutts_event_system(0);
      const selected = events ? objects.indexOf(a.mutts_selected(events, 0)) : -1;
      if (selected >= 0 && ['ArrowUp', 'ArrowDown', 'Enter', ' '].includes(key)) {
        if (key === 'Enter' || key === ' ') a.mutts_submit(buttons[selected], 0, 0);
        else focusButton(objects[Math.max(0, Math.min(objects.length - 1, selected + (key === 'ArrowUp' ? -1 : 1)))]);
        return true;
      }
      const normalized = key.length === 1 ? key.toLowerCase() : key;
      if (!shortcutKeys.has(normalized) || (!previewFocused && selected < 0 && events && a.mutts_selected(events, 0))) return false;
      focusPreview();
      previewFocused = true;
      input.press(source, normalized);
      return true;
    };
    const poll = () => {
      requestAnimationFrame(poll);
      if (a.mutts_export_pending.value) {
        const animation = a.mutts_export_pending.value === 2;
        a.mutts_export_pending.value = 0;
        if (animation) window.MUTTSExport.animation(module, word(module, a.mutts_editor.value, 20));
        else window.MUTTSExport.download();
      }
      const resetting = a.mutts_reset_pending.value;
      if (resetting) {
        a.mutts_reset_pending.value = 0;
        a.mutts_roll_pending.value = 0;
      } else {
        if (!a.mutts_roll_pending.value) return;
        a.mutts_roll_pending.value--;
      }
      const action = resetting ? 'Reset' : 'Randomize';
      try {
        if (resetting) {
          input.resetPreview();
          reset(module, defaults);
        } else {
          randomize(module);
        }
      } catch (error) {
        console.error(action + ' failed:', error);
        window.alert(action + ' could not finish.');
      } finally {
        focusButton(resetting ? resetObject : randomObject);
      }
    };
    requestAnimationFrame(poll);
  }

  window.MUTTSRandomize = { build: 135, connect, submit: (...args) => submit(...args) };
})();
