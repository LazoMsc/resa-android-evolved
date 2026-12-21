package org.resa.evolved;

import java.io.*;
import java.util.zip.*;
import java.lang.reflect.Proxy;
import android.content.SharedPreferences;
import android.system.Os;

public class ModPlanTest {
    static void check(boolean ok) {
        if (!ok) throw new AssertionError();
    }

    static void mod(File root, String id, String fields) throws Exception {
        File d = new File(root,id);
        check(d.mkdir());
        try (FileWriter w = new FileWriter(new File(d,"mod.json"))) {
            w.write("{\"schema_version\":1,\"id\":\""+id+"\",\"name\":\"test\",\"version\":\"1\""+fields+"}");
        }
    }

    public static void main(String[] args) throws Exception {
        File root = new File(args[0],"mods");
        check(root.mkdir());
        SharedPreferences prefs = (SharedPreferences) Proxy.newProxyInstance(ModPlanTest.class.getClassLoader(),
            new Class[]{SharedPreferences.class}, (o,m,a)->a[1]);
        ModPlan.prepare(root,prefs);
        check(Os.getenv("RESA_MOD_ORDER").equals(""));
        mod(root,"a",",\"dependencies\":[\"b\"]");
        mod(root,"b",",\"dependencies\":[\"a\"]");
        mod(root,"c",",\"dependencies\":[\"absent\"]");
        mod(root,"z",",\"priority\":100,\"conflicts\":[\"d\"]");
        mod(root,"d","");
        mod(root,"e",",\"enabled\":false");
        mod(root,"f",",\"dependencies\":[\"z\"]");
        check(new File(root,"Legacy").mkdir());
        File example = new File(root,"Texture");
        check(example.mkdir());
        ModZip.extract(new FileInputStream(new File(args[0],"texture_mod.zip")),example);
        ModPlan.prepare(root,prefs);
        System.out.println(Os.getenv("RESA_MOD_ORDER"));
        check(Os.getenv("RESA_MOD_ORDER").equals("z\nTexture\nf\nLegacy\n"));
        check(Os.getenv("RESA_TEXTURES").contains("/example_surface\n"));
        for (String name : new String[]{"../escape","/absolute","code.so","sub/../../out"}) {
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            try (ZipOutputStream zip = new ZipOutputStream(bytes)) {
                zip.putNextEntry(new ZipEntry(name));
                zip.write(1);
            }
            try {
                ModZip.extract(new ByteArrayInputStream(bytes.toByteArray()),example);
                throw new AssertionError(name);
            } catch (IOException expected) {}
        }
        ModZip.discard(root);
        System.out.println("PASS ModPlan + ModZip");
    }
}
