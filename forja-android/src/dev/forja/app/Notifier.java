package dev.forja.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;

/** Channels and posting shared by the JS bridge and the streak receiver. */
final class Notifier {
    static final String STAGES = "stages";
    static final String STREAK = "streak";
    static final java.util.regex.Pattern ROUTE = java.util.regex.Pattern.compile("[a-z0-9:-]{1,120}");

    private Notifier() {}

    static void createChannels(Context c) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        NotificationChannel stages = new NotificationChannel(STAGES, "Stage completions", NotificationManager.IMPORTANCE_DEFAULT);
        stages.setDescription("Tells you when you clear a stage or finish a course");
        NotificationChannel streak = new NotificationChannel(STREAK, "Streak", NotificationManager.IMPORTANCE_DEFAULT);
        streak.setDescription("Streak milestones and the evening reminder");
        nm.createNotificationChannel(stages);
        nm.createNotificationChannel(streak);
    }

    static boolean allowed(Context c) {
        if (android.os.Build.VERSION.SDK_INT >= 33
            && c.checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) return false;
        return c.getSystemService(NotificationManager.class).areNotificationsEnabled();
    }

    static void post(Context c, String channel, int id, String title, String body, String deepLink) {
        if (!allowed(c)) return;
        String route = deepLink != null && ROUTE.matcher(deepLink).matches() ? deepLink : "";
        Intent open = new Intent(c, MainActivity.class)
            .setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP)
            .putExtra(MainActivity.EXTRA_ROUTE, route);
        PendingIntent pi = PendingIntent.getActivity(c, id, open, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        Notification n = new Notification.Builder(c, channel)
            .setSmallIcon(R.drawable.ic_stat_forja)
            .setColor(0xFF54D1A4)
            .setContentTitle(title == null ? "forja" : title)
            .setContentText(body)
            .setStyle(new Notification.BigTextStyle().bigText(body))
            .setAutoCancel(true)
            .setContentIntent(pi)
            .build();
        c.getSystemService(NotificationManager.class).notify(id, n);
    }
}
