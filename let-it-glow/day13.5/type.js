// Day 13.5 – the Flipper as a USB keyboard: build a message, and it types the say.sh command for you.
// Runs on the Flipper: copy it to SD Card/apps/Scripts/ and open it from Apps > Scripts.
// Plug the Flipper into your computer, and click on a terminal in the repo folder first:
// a keyboard types into whatever window is in front.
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
let badusb = require("badusb");

// What to type before the message. The -- means "no more options", so any message is safe after it.
let command = "./let-it-glow/day12.5/say.sh -- ";

// Which keyboard your computer thinks it has. If symbols come out wrong, try another file from
// SD Card/badusb/assets/layouts, such as en-UK.kl
let layout = "/ext/badusb/assets/layouts/en-US.kl";

// The same 8 as EMOTICONS in scroller.py. Drawn your own there? Change the name here too.
let pictures = [
    "/tree", "/snow", "/present", "/star", "/bell", "/heart", "/cane", "/smile",
    "!", "?", ".", ",", "'", "-", ":", "&",
];

let app = {
    eventLoop: eventLoop,
    gui: gui,
    notify: notify,
    badusb: badusb,
    command: command,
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
            "Type it",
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
            app.showResult(app, "Too long", "That didn't fit.\nType it, or undo a piece.");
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

    // Put the message in single quotes, so the shell leaves it alone. A ' inside it becomes '\''
    quote: function (text) {
        let quoted = "'";
        for (let i = 0; i < text.length; i++) {
            let letter = text.slice(i, i + 1);
            quoted += letter === "'" ? "'\\''" : letter;
        }
        return quoted + "'";
    },

    send: function (app) {
        if (app.isEmpty(app)) {
            app.showResult(app, "Nothing to type", "Add some words first.");
            return;
        }
        if (!app.badusb.isConnected()) {
            app.notify.error();
            app.showResult(app, "Not connected", "Plug the Flipper into\nyour computer.");
            return;
        }
        app.badusb.press("CTRL", "c");      // stop the last message's scroll, if it's still going
        delay(1500);                        // give the terminal its prompt back
        app.badusb.print(app.command + app.quote(app.message(app)), 10);
        delay(300);                         // let the terminal catch up before Enter
        app.badusb.press("ENTER");          // its own key press: println's Enter didn't land on a Mac
        app.notify.success();
        app.showResult(app, "Typed!", "Look at your computer.");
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

// Any ID will do, as long as no real keyboard uses it. These are the ones in Flipper's own demo.
badusb.setup({ vid: 0xAAAA, pid: 0xBBBB, mfrName: "Flipper", prodName: "Zero", layoutPath: layout });
app.showMenu(app);
eventLoop.run();
badusb.quit();      // back to being a Flipper, so qFlipper can see it again
