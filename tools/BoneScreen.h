// A screen that is written in Blood, with Bone Native. All three on the main thread.
//
//     let page = BoneScreenOpen("hello") { text in if text == "done" { self.dismiss(animated: true); BoneScreenClose() } }
//     present(page, animated: true)
#import <UIKit/UIKit.h>

NS_ASSUME_NONNULL_BEGIN

/// Makes the screen, which you show as you show any other. It hears `words` first (`v.on_host`), and `heard` gets what it tells (`cmds.tell_host`). One can be
/// open at a time: another one closes the one before. When its own code has stopped, `heard` gets a text that begins with "bone stopped: ", and then the screen leaves.
FOUNDATION_EXPORT UIViewController *BoneScreenOpen(NSString *words, void (^_Nullable heard)(NSString *text)) NS_RETURNS_RETAINED;

/// Says something to the screen that is open. NO when there is none.
FOUNDATION_EXPORT BOOL BoneScreenSay(NSString *words);

/// Ends it: its state is gone, its sound stops, and it tells nothing more. Call it when the screen has left, whichever way it did.
FOUNDATION_EXPORT void BoneScreenClose(void);

NS_ASSUME_NONNULL_END
