package app.tuandev.battery;

import android.app.Activity;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.BatteryManager;
import java.util.function.BiConsumer;

/** The class that Bone Native asks. Its name is in addon.json. */
public final class BatteryAddon {
    private static String last;

    /** Once, before the first question. */
    public static void start(Activity page, BiConsumer<String, String> say) {
        // The page may go and come, so the app itself listens. Only Android sends this one, so nobody else can.
        page.getApplicationContext().registerReceiver(new BroadcastReceiver() {
            @Override public void onReceive(Context context, Intent intent) {
                String now = level(intent);
                if (now == null || now.equals(last)) return;
                last = now;
                say.accept("battery.changed", now);
            }
        }, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
    }

    /** On the main thread. False when it does not know `what`. Otherwise it calls `answer` once, now or later, on any thread. */
    public static boolean ask(Activity page, String what, String args, BiConsumer<Boolean, String> answer) {
        if (!what.equals("get")) return false;
        // Without a receiver this only gives what is known now.
        String now = level(page.registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED)));
        if (now == null) answer.accept(false, "This phone does not say how full its battery is."); else answer.accept(true, now);
        return true;
    }

    private static String level(Intent about) {
        if (about == null) return null;
        int level = about.getIntExtra(BatteryManager.EXTRA_LEVEL, -1), whole = about.getIntExtra(BatteryManager.EXTRA_SCALE, -1);
        if (level < 0 || whole <= 0) return null;
        return "[" + (double) level / whole + "," + (about.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0) + "]";
    }
}
