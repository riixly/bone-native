// The one thing that Blood cannot do here. iOS looks for the class of the sheet by its name as soon as the extension begins, and the App Store takes only
// extensions that begin in Apple's own NSExtensionMain. So the class must be there before that: a constructor runs while iOS loads the program.
extern void receive_extension_open(void);

__attribute__((constructor)) static void receive_open(void) { receive_extension_open(); }
