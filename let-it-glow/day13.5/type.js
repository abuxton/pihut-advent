// Day 13.5 – the Flipper as a USB keyboard: build a message, and it types the say.sh command for you.
// Runs on the Flipper: copy it to SD Card/apps/Scripts/ and open it from Apps > Scripts.
// Plug the Flipper into your computer, and click on a terminal in the repo folder first:
// a keyboard types into whatever window is in front.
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
    maxLength: 160,
    pieces: [],     // the message so far, e.g. ["Merry Christmas", "/tree", "|", "Hello"]
    views: {
        menu: submenuView.makeWith({ header: "Say something" }, [
            "Add words",
            "Add picture or symbol",
            "Type it",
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
        if (app.pieces.length === 0) {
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
        app.badusb.println(app.command + app.quote(app.message(app)), 10);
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

// Any ID will do, as long as no real keyboard uses it. These are the ones in Flipper's own demo.
badusb.setup({ vid: 0xAAAA, pid: 0xBBBB, mfrName: "Flipper", prodName: "Zero", layoutPath: layout });
app.showMenu(app);
eventLoop.run();
badusb.quit();      // back to being a Flipper, so qFlipper can see it again
