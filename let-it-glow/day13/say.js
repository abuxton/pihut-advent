// Day 13 – Day 12.5's say.sh, but on a Flipper Zero: build a message, send it to the Pico, watch it scroll.
// Runs on the Flipper: copy it to SD Card/apps/Scripts/ and open it from Apps > Scripts.
// The Pico must be running scroller.py, wired as in the README (Flipper 13 -> GP1, 14 -> GP0, GND).
// 5V on GPIO has to be switched on by hand: GPIO > 5V on GPIO > ON. A script can't do it.
//
// The Flipper's keyboard only has letters, numbers and _ so the message is built in pieces:
// words from the keyboard, emoticons and punctuation from a list. Each piece goes on the row
// you're writing: the top one to start with, or the bottom one after "Top or bottom row".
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
    rowNames: ["Top", "Bottom"],
    rowWords: ["top", "bottom"],
    maxLength: 160,
    rows: [[], []], // the pieces on each row, e.g. [["Merry Christmas", "/tree"], ["Hello", "!"]]
    row: 0,         // the row you're writing on: 0 is the top, 1 the bottom
    views: {
        menu: submenuView.makeWith({ header: "Top:" }, [
            "Add words",
            "Add picture or symbol",
            "Send to the Pico",
            "Top or bottom row",
            "Undo last piece",
            "Clear...",
            "Show the message",
        ]),
        words: textInputView.makeWith({
            header: "Words (_ is a space)",
            minLength: 1,
            maxLength: 60,
        }),
        pictures: submenuView.makeWith({ header: "Picture or symbol" }, pictures),
        rowChoice: submenuView.makeWith({ header: "Write on which row?" }, [
            "Top row",
            "Bottom row",
        ]),
        clearChoice: submenuView.makeWith({ header: "Clear what?" }, [
            "Clear the top row",
            "Clear the bottom row",
            "Clear both rows",
        ]),
        result: dialogView.makeWith({ center: "OK" }),
    },

    // Join one row's pieces: a space between them, except around punctuation ("Hi" "!" is "Hi!")
    join: function (pieces) {
        let text = "";
        for (let i = 0; i < pieces.length; i++) {
            let piece = pieces[i];
            let last = i > 0 ? pieces[i - 1] : "";
            let hugsLeft = "!?.,'-:".indexOf(piece) >= 0;
            let hugsRight = last === "'" || last === "-";
            if (i > 0 && !hugsLeft && !hugsRight) text += " ";
            text += piece;
        }
        return text;
    },

    // The whole message, as scroller.py wants it: the bottom row, if there is one, after a |
    message: function (app) {
        let text = app.join(app.rows[0]);
        if (app.rows[1].length > 0) text += "|" + app.join(app.rows[1]);
        return text;
    },

    isEmpty: function (app) {
        return app.rows[0].length === 0 && app.rows[1].length === 0;
    },

    // The end of some text, if it's longer than will fit
    tail: function (text, fits) {
        if (text.length <= fits) return text;
        return ".." + text.slice(text.length - fits + 2);
    },

    // Back to the menu, with the row you're writing and the end of it across the top.
    // Always arrive from another view: the Flipper doesn't redraw a menu that's already showing.
    showMenu: function (app) {
        let name = app.rowNames[app.row] + ": ";
        app.views.menu.set("header", name + app.tail(app.join(app.rows[app.row]), 20 - name.length));
        app.gui.viewDispatcher.switchTo(app.views.menu);
    },

    showResult: function (app, header, text) {
        app.views.result.set("header", header);
        app.views.result.set("text", text);
        app.gui.viewDispatcher.switchTo(app.views.result);
    },

    // Both rows on one screen
    showMessage: function (app) {
        if (app.isEmpty(app)) {
            app.showResult(app, "Nothing yet", "Add some words first.");
            return;
        }
        let top = app.join(app.rows[0]);
        let bottom = app.join(app.rows[1]);
        if (top.length === 0) top = "(empty)";
        if (bottom.length === 0) bottom = "(empty)";
        app.showResult(app, "Your message", "T: " + app.tail(top, 18) + "\nB: " + app.tail(bottom, 18));
    },

    add: function (app, piece) {
        app.rows[app.row].push(piece);
        if (app.message(app).length > app.maxLength) {
            app.undoQuietly(app);
            app.showResult(app, "Too long", "That didn't fit.\nSend it, or undo a piece.");
            return;
        }
        app.showMenu(app);
    },

    // Take the last piece off the row you're writing. A plain loop, not splice
    undoQuietly: function (app) {
        let pieces = app.rows[app.row];
        let kept = [];
        for (let i = 0; i < pieces.length - 1; i++) kept.push(pieces[i]);
        app.rows[app.row] = kept;
    },

    undo: function (app) {
        let pieces = app.rows[app.row];
        let name = app.rowWords[app.row];
        if (pieces.length === 0) {
            app.showResult(app, "Nothing to undo", "The " + name + " row is empty.");
            return;
        }
        let last = pieces[pieces.length - 1];
        app.undoQuietly(app);
        app.showResult(app, "Undone", "Took " + last + "\noff the " + name + " row.");
    },

    clear: function (app, which) {
        if (which === 2) {
            app.rows = [[], []];
            app.row = 0;
            app.showResult(app, "Cleared", "Both rows empty.\nBack to the top row.");
            return;
        }
        app.rows[which] = [];
        app.row = which;
        app.showResult(app, "Cleared", app.rowNames[which] + " row empty.\nWriting on it now.");
    },

    // One line each way: "SAY <message>", and the Pico answers "SAID" once it's on the screen
    send: function (app) {
        if (app.isEmpty(app)) {
            app.showResult(app, "Nothing to send", "Add some words first.");
            return;
        }
        app.serial.readAny(10);     // throw away anything old, so it can't pass for the answer
        app.serial.write("\nSAY " + app.message(app) + "\n");
        if (app.serial.expect("SAID", 2000) === undefined) {
            app.notify.error();
            app.showResult(app, "No answer", "Is 5V on GPIO on?\nIs scroller.py running?\nCheck 13-GP1, 14-GP0, GND");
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
        app.gui.viewDispatcher.switchTo(app.views.rowChoice);
    } else if (index === 4) {
        app.undo(app);
    } else if (index === 5) {
        app.gui.viewDispatcher.switchTo(app.views.clearChoice);
    } else if (index === 6) {
        app.showMessage(app);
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

eventLoop.subscribe(app.views.rowChoice.chosen, function (_sub, index, app) {
    app.row = index;
    app.showMenu(app);
}, app);

eventLoop.subscribe(app.views.clearChoice.chosen, function (_sub, index, app) {
    app.clear(app, index);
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
