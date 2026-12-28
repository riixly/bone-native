package addon.NAME;

import android.app.Activity;
import java.util.function.BiConsumer;
import org.json.JSONArray;
import org.json.JSONException;

/** The class that Bone Native asks. Its name is in addon.json. */
public final class NameAddon {
    /** Once, before the first question. News: say.accept("NAME.changed", "[1]"), on any thread. Leave it out if there are none. */
    public static void start(Activity page, BiConsumer<String, String> say) {}

    /** On the main thread. `what` is what stands after the point. False when it does not know it. Otherwise it calls `answer` once, now or later, on any thread. */
    public static boolean ask(Activity page, String what, String args, BiConsumer<Boolean, String> answer) {
        if (!what.equals("hello")) return false;
        try {
            answer.accept(true, new JSONArray().put("Hello " + new JSONArray(args).getString(0)).toString());
        } catch (JSONException wrong) {
            answer.accept(false, "NAME.hello wants one name.");
        }
        return true;
    }
}
