// Day 13 – Day 12.5's say.sh, but on a Flipper Zero: build a message, send it to the Pico, watch it scroll.
// Runs on the Flipper: copy it to SD Card/apps/Scripts/ and open it from Apps > Scripts.
// The Pico must be running scroller.py, wired as in the README (Flipper 13 -> GP1, 14 -> GP0, GND).
//
// The Flipper's keyboard only has letters, numbers and _ so the message is built in pieces:
// words from the keyboard, emoticons and punctuation from a list.
//
// Its JavaScript has no closures: a function can't see variables outside itself. So everything
// lives in one object, app, and each function is handed it as an argument.
checkSdkCompatibility(1, 0);

let eventLoop = require("event_loop");
let gui = require("gui");
let submenuView = require("gui/submenu");
let textInputView = require("gui/text_input");
let dialogView = require("gui/dialog");
let notify = require("notification");
let serial = require("serial");

// The same 8 as EMOTICONS in scroller.py. Drawn your own there? Change the name here too.
let pictures = [
    "/tree", "/snow", "/present", "/star", "/bell", "/heart", "/cane", "/smile",
    "!", "?", ".", ",", "'", "-", ":", "&",
];

let app = {
    eventLoop: eventLoop,
    gui: gui,
    notify: notify,
    serial: serial,
    pictures: pictures,
    maxLength: 160,
    pieces: [],     // the message so far, e.g. ["Merry Christmas", "/tree", "|", "Hello"]
    views: {
        menu: submenuView.makeWith({ header: "Say something" }, [
            "Add words",
            "Add picture or symbol",
            "Send to the Pico",
            "Start the bottom row",
            "Undo last piece",
            "Clear message",
        ]),
        words: textInputView.makeWith({
            header: "Words (_ is a space)",
            minLength: 1,
            maxLength: 60,
        }),
        pictures: submenuView.makeWith({ header: "Picture or symbol" }, pictures),
        result: dialogView.makeWith({ center: "OK" }),
    },

    // Join the pieces: a space between them, except around punctuation ("Hi" "!" is "Hi!")
    message: function (app) {
        let text = "";
        for (let i = 0; i < app.pieces.length; i++) {
            let piece = app.pieces[i];
            let last = i > 0 ? app.pieces[i - 1] : "";
            let hugsLeft = "!?.,'-:".indexOf(piece) >= 0;
            let hugsRight = last === "'" || last === "-";
            if (i > 0 && !hugsLeft && !hugsRight) text += " ";
            text += piece;
        }
        return text;
    },

    // Back to the menu, with the end of the message across the top
    showMenu: function (app) {
        let text = app.message(app);
        if (text.length === 0) text = "Say something";
        if (text.length > 20) text = ".." + text.slice(text.length - 18);
        app.views.menu.set("header", text);
        app.gui.viewDispatcher.switchTo(app.views.menu);
    },

    showResult: function (app, header, text) {
        app.views.result.set("header", header);
        app.views.result.set("text", text);
        app.gui.viewDispatcher.switchTo(app.views.result);
    },

    add: function (app, piece) {
        app.pieces.push(piece);
        if (app.message(app).length > app.maxLength) {
            app.pieces.splice(app.pieces.length - 1, 1);
            app.showResult(app, "Too long", "That didn't fit.\nSend it, or undo a piece.");
            return;
        }
        app.showMenu(app);
    },

    // One line each way: "SAY <message>", and the Pico answers "SAID" once it's on the screen
    send: function (app) {
        if (app.pieces.length === 0) {
            app.showResult(app, "Nothing to send", "Add some words first.");
            return;
        }
        app.serial.readAny(10);     // throw away anything old, so it can't pass for the answer
        app.serial.write("\nSAY " + app.message(app) + "\n");
        if (app.serial.expect("SAID", 2000) === undefined) {
            app.notify.error();
            app.showResult(app, "No answer", "Is scroller.py running?\nCheck 13-GP1, 14-GP0, GND");
        } else {
            app.notify.success();
            app.showResult(app, "Sent!", "It's on the screen.");
        }
    },
};

eventLoop.subscribe(app.views.menu.chosen, function (_sub, index, app) {
    if (index === 0) {
        app.views.words.set("defaultText", "");
        app.gui.viewDispatcher.switchTo(app.views.words);
    } else if (index === 1) {
        app.gui.viewDispatcher.switchTo(app.views.pictures);
    } else if (index === 2) {
        app.send(app);
    } else if (index === 3) {
        if (app.message(app).indexOf("|") >= 0) {
            app.showResult(app, "Already there", "The LCD only has two rows.");
        } else {
            app.add(app, "|");
        }
    } else if (index === 4) {
        if (app.pieces.length > 0) app.pieces.splice(app.pieces.length - 1, 1);
        app.showMenu(app);
    } else if (index === 5) {
        app.pieces = [];
        app.showMenu(app);
    }
}, app);

eventLoop.subscribe(app.views.words.input, function (_sub, typed, app) {
    let words = "";
    for (let i = 0; i < typed.length; i++) {
        let letter = typed.slice(i, i + 1);
        words += letter === "_" ? " " : letter;
    }
    app.add(app, words);
}, app);

eventLoop.subscribe(app.views.pictures.chosen, function (_sub, index, app) {
    app.add(app, app.pictures[index]);
}, app);

eventLoop.subscribe(app.views.result.input, function (_sub, _button, app) {
    app.showMenu(app);
}, app);

// Back: from the menu it leaves the app, from anywhere else it returns to the menu
eventLoop.subscribe(gui.viewDispatcher.navigation, function (_sub, _item, app) {
    if (app.gui.viewDispatcher.currentView === app.views.menu) {
        app.eventLoop.stop();
        return;
    }
    app.showMenu(app);
}, app);

serial.setup("usart", 115200);      // pins 13 (TX) and 14 (RX)
app.showMenu(app);
eventLoop.run();
serial.end();
