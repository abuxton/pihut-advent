// Day 13 – the strand's lights, picked from a Flipper Zero.
// Runs on the Flipper: copy it to SD Card/apps/Scripts/ and open it from Apps > Scripts.
// The Pico must be running Day 13's scroller.py, wired as in the README (Flipper 13 -> GP1, 14 -> GP0, GND).
// 5V on GPIO has to be switched on by hand: GPIO > 5V on GPIO > ON. A script can't do it.
//
// All on the pad: Up and Down to move (hold to keep going), OK to send, Back to go back.
// Each OK sends at once, so you can run up and down the list watching the strand change.
//
// Its JavaScript has no closures: a function can't see variables outside itself. So everything
// lives in one object, app, and each function is handed it as an argument.
checkSdkCompatibility(1, 0);

let eventLoop = require("event_loop");
let gui = require("gui");
let submenuView = require("gui/submenu");
let dialogView = require("gui/dialog");
let notify = require("notification");
let serial = require("serial");

// What's on the menu, and the word the Pico knows it by: the same as SOLIDS and PATTERNS in scroller.py
let labels = [
    "Brightness...",
    "Twinkle",
    "Rainbow",
    "Candy cane",
    "Chase",
    "Fire",
    "Sparkle",
    "Breathe",
    "Warm white",
    "Red",
    "Green",
    "Blue",
    "Gold",
    "Purple",
    "Red & green",
    "Red, green & gold",
    "Ice: blue & white",
    "Off",
];
let words = [
    "",        // Brightness... opens its own menu
    "twinkle", "rainbow", "candy", "chase", "fire", "sparkle", "breathe",
    "warm", "red", "green", "blue", "gold", "purple", "christmas", "festive", "ice",
    "off",
];

let app = {
    eventLoop: eventLoop,
    gui: gui,
    notify: notify,
    serial: serial,
    labels: labels,
    words: words,
    views: {
        menu: submenuView.makeWith({ header: "Lights: OK to send" }, labels),
        brightness: submenuView.makeWith({ header: "How bright?" }, [
            "1  dimmest",
            "2",
            "3",
            "4",
            "5  brightest, as Day 10",
        ]),
        result: dialogView.makeWith({ center: "OK" }),
    },

    showResult: function (app, header, text) {
        app.views.result.set("header", header);
        app.views.result.set("text", text);
        app.gui.viewDispatcher.switchTo(app.views.result);
    },

    // One line each way: "LIGHTS rainbow" or "LIGHTS level 3", and the Pico answers "LIT".
    // On success the screen stays where it is, so the next press is ready to go;
    // the Flipper's LED blinks green to say it worked.
    send: function (app, word) {
        app.serial.readAny(10);     // throw away anything old, so it can't pass for the answer
        app.serial.write("\nLIGHTS " + word + "\n");
        if (app.serial.expect("LIT", 2000) === undefined) {
            app.notify.error();
            app.showResult(app, "No answer", "Is 5V on GPIO on? Is it\nDay 13's scroller.py?\nCheck 13-GP1, 14-GP0, GND");
            return false;
        }
        app.notify.success();
        return true;
    },
};

eventLoop.subscribe(app.views.menu.chosen, function (_sub, index, app) {
    if (index === 0) {
        app.gui.viewDispatcher.switchTo(app.views.brightness);
        return;
    }
    app.send(app, app.words[index]);
}, app);

eventLoop.subscribe(app.views.brightness.chosen, function (_sub, index, app) {
    let levels = ["1", "2", "3", "4", "5"];   // a list, rather than turning a number into text
    if (app.send(app, "level " + levels[index])) {
        app.gui.viewDispatcher.switchTo(app.views.menu);
    }
}, app);

eventLoop.subscribe(app.views.result.input, function (_sub, _button, app) {
    app.gui.viewDispatcher.switchTo(app.views.menu);
}, app);

// Back: from the menu it leaves the app, from anywhere else it returns to the menu
eventLoop.subscribe(gui.viewDispatcher.navigation, function (_sub, _item, app) {
    if (app.gui.viewDispatcher.currentView === app.views.menu) {
        app.eventLoop.stop();
        return;
    }
    app.gui.viewDispatcher.switchTo(app.views.menu);
}, app);

serial.setup("usart", 115200);      // pins 13 (TX) and 14 (RX)
gui.viewDispatcher.switchTo(app.views.menu);
eventLoop.run();
serial.end();
