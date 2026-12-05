package dev.forja.app;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneId;

/**
 * Evening streak reminder. The UI pushes its streak state into SharedPreferences
 * (ForjaNative.syncStreak); an inexact alarm wakes this receiver once a day and it
 * posts only if the learner has a live streak and has not been active today.
 */
public class StreakReceiver extends BroadcastReceiver {
    static final int REMIND_ID = 4242;

    @Override
    public void onReceive(Context ctx, Intent intent) {
        String a = intent.getAction();
        SharedPreferences p = prefs(ctx);
        if (Intent.ACTION_BOOT_COMPLETED.equals(a)) {
            // The alarm was lost while the phone was off: catch up if today's reminder time has passed.
            if (LocalDateTime.now().getHour() >= p.getInt("remind_hour", 20)) remind(ctx, false);
        } else if (a == null || a.equals("dev.forja.app.STREAK_ALARM")) {
            remind(ctx, false);
        } // TIMEZONE_CHANGED, TIME_SET, MY_PACKAGE_REPLACED: just reschedule
        schedule(ctx);
    }

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("forja", Context.MODE_PRIVATE); }

    /** Post the reminder now if it is due. Returns whether it was posted. */
    static boolean remind(Context ctx, boolean force) {
        SharedPreferences p = prefs(ctx);
        if (!p.getBoolean("remind_on", true)) return false;
        int streak = p.getInt("streak", 0);
        String last = p.getString("last_active", "");
        LocalDate today = LocalDate.now();
        if (!force && today.toString().equals(p.getString("last_reminded_day", ""))) return false;   // once per day
        // A live streak means the last active day is yesterday; today's activity cancels the reminder.
        if (streak < 1 || !last.equals(today.minusDays(1).toString())) return false;
        String label = p.getString("next_label", "");
        String route = p.getString("next_route", "");
        String body = label.isEmpty() ? "Clear a stage today to keep it going." : label + " is waiting.";
        p.edit().putString("last_reminded_day", today.toString()).apply();
        Notifier.post(ctx, Notifier.STREAK, REMIND_ID, "\uD83D\uDD25 Keep your " + streak + " day streak", body, route);
        return true;
    }

    static PendingIntent alarmIntent(Context ctx) {
        return PendingIntent.getBroadcast(ctx, 1, new Intent(ctx, StreakReceiver.class).setAction("dev.forja.app.STREAK_ALARM"),
            PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    /** (Re)schedule the next daily alarm, or cancel it when the reminder is off. */
    static void schedule(Context ctx) {
        AlarmManager am = ctx.getSystemService(AlarmManager.class);
        PendingIntent pi = alarmIntent(ctx);
        SharedPreferences p = prefs(ctx);
        if (!p.getBoolean("remind_on", true)) { am.cancel(pi); return; }
        int hour = Math.max(0, Math.min(23, p.getInt("remind_hour", 20)));
        LocalDateTime at = LocalDate.now().atTime(hour, 0);
        if (!at.isAfter(LocalDateTime.now().plusMinutes(1))) at = at.plusDays(1);
        long ms = at.atZone(ZoneId.systemDefault()).toInstant().toEpochMilli();
        am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, ms, pi); // inexact: no exact-alarm permission needed
    }
}
