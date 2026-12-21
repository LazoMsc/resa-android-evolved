package org.resa.evolved;

import android.app.*;
import android.net.Uri;
import android.os.Environment;
import android.widget.Toast;
import java.io.*;
import java.util.*;
import java.util.zip.*;

final class ModZip {
    static final int REQUEST = 4702;

    static void extract(InputStream stream, File stage) throws IOException {
        byte[] buffer = new byte[32768];
        long total = 0;
        Set<String> paths = new HashSet<>();
        try (ZipInputStream zip = new ZipInputStream(new BufferedInputStream(stream))) {
            for (ZipEntry e; (e=zip.getNextEntry())!=null;) {
                String path = e.getName();
                if (path.length()>240 || paths.size()>=4096 || !paths.add(path.toLowerCase(Locale.ROOT))
                    || path.matches("(?is).*\\.(so|dll|asi|exe|apk|dex|jar|cleo)"))
                    throw new IOException("Entrada no permitida");
                for (String part : path.split("/",-1))
                    if (!part.matches("[a-zA-Z0-9_ -][a-zA-Z0-9_ .-]*"))
                        throw new IOException("Ruta no permitida");
                File target = new File(stage,path);
                if (!target.getCanonicalPath().startsWith(stage.getCanonicalPath()+"/"))
                    throw new IOException("Ruta externa");
                target.getParentFile().mkdirs();
                if (!target.createNewFile()) throw new IOException("Duplicado");
                try (OutputStream out = new FileOutputStream(target)) {
                    for (int n; (n=zip.read(buffer))!=-1;) {
                        total += n;
                        if (total>268435456L) throw new IOException("ZIP mayor a 256 MiB");
                        out.write(buffer,0,n);
                    }
                }
            }
        }
    }

    static void discard(File folder) {
        if (java.nio.file.Files.isSymbolicLink(folder.toPath())) { folder.delete(); return; }
        File[] children = folder.listFiles();
        if (children!=null) for (File child : children) discard(child);
        folder.delete();
    }

    static void inspect(Activity a, Uri uri) {
        File root = new File(new File(Environment.getExternalStorageDirectory(), InicioActivity.CARPETA),"modloader");
        File stage = new File(root,".stage-"+UUID.randomUUID());
        new Thread(() -> {
            if (!stage.mkdirs()) {
                a.runOnUiThread(()->Toast.makeText(a,"Sin acceso a modloader",1).show());
                return;
            }
            try {
                try (InputStream in = a.getContentResolver().openInputStream(uri)) { extract(in,stage); }
                if (!new File(stage,"mod.json").isFile()) throw new IOException("Falta mod.json");
                ModPlan m = new ModPlan(stage,a.getSharedPreferences("modplan",0));
                if (!m.error.isEmpty() && !"Desactivado".equals(m.error)) throw new IOException(m.error);
                File target = new File(root,m.id);
                if (target.exists()) throw new IOException("Carpeta ya instalada");
                a.runOnUiThread(() -> {
                    if (a.isFinishing() || a.isDestroyed()) { discard(stage); return; }
                    new AlertDialog.Builder(a).setTitle(m.name)
                        .setMessage(m.id+"\nInstalar solo contenido de confianza. Puede incluir scripts.")
                        .setNegativeButton("Cancelar",null)
                        .setPositiveButton("Instalar",(dialog,i)->{
                            boolean ok = !target.exists() && stage.renameTo(target);
                            Toast.makeText(a,ok?"Instalado. Reinicia el juego":"Error al instalar",1).show();
                        }).setOnDismissListener(dialog->discard(stage)).show();
                });
            } catch (Exception e) {
                discard(stage);
                a.runOnUiThread(()->Toast.makeText(a,"ZIP: "+e.getMessage(),1).show());
            }
        },"ModZip").start();
    }
}
