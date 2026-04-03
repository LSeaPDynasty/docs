# Java 基础知识

## 1. JDK 和 JRE 有什么区别？

### 答案：
- **JDK (Java Development Kit)**：Java开发工具包，包含了JRE以及开发工具（如javac编译器、jdb调试器等）
- **JRE (Java Runtime Environment)**：Java运行时环境，包含JVM和Java类库，用于运行Java程序

### 关系图：
```
JDK = JRE + 开发工具
JRE = JVM + Java类库
```

### 使用场景：
- **开发人员**：需要安装JDK
- **普通用户**：只需安装JRE即可运行Java程序

---

## 2. == 和 equals 的区别是什么？

### 答案：
- **==**：比较的是**内存地址**（引用是否指向同一对象）
- **equals()**：比较的是**对象内容**（默认也是比较地址，但可被重写）

### 代码示例：
```java
String s1 = new String("hello");
String s2 = new String("hello");
String s3 = "hello";
String s4 = "hello";

// == 比较
System.out.println(s1 == s2);        // false（不同对象）
System.out.println(s3 == s4);        // true（字符串常量池同一对象）

// equals() 比较
System.out.println(s1.equals(s2));   // true（内容相同）
```

### 注意事项：
- 基本类型用 `==` 比较值
- 引用类型用 `equals()` 比较内容（已重写的情况下）

---

## 3. 两个对象的 hashCode()相同，则 equals()也一定为 true，对吗？

### 答案：
**不对**。hashCode()相同，equals()不一定为true。

### 原因：
这是**哈希碰撞**现象。哈希算法会将不同的输入映射到相同的哈希值。

### 代码示例：
```java
String s1 = "通话";
String s2 = "重地";

System.out.println(s1.hashCode());  // 1179395
System.out.println(s2.hashCode());  // 1179395
System.out.println(s1.equals(s2)); // false
```

### 重要规则：
- equals()为true → hashCode()必须相同
- hashCode()相同 → equals()不一定为true
- hashCode()不同 → equals()一定为false

---

## 4. final 在 java 中有什么作用？

### 答案：
final关键字可以修饰**类、方法、变量**，表示"不可改变"。

### 1) 修饰类
```java
public final class String {
    // String类不能被继承
}
```

### 2) 修饰方法
```java
public class Parent {
    public final void method() {
        // 方法不能被重写
    }
}
```

### 3) 修饰变量
```java
// 基本类型：值不能改变
final int MAX_VALUE = 100;

// 引用类型：引用不能改变，但对象内容可变
final List<String> list = new ArrayList<>();
list.add("hello");  // ✅ 可以
// list = new ArrayList<>();  // ❌ 编译错误

// 常量命名规范：全大写，下划线分隔
static final int DEFAULT_PORT = 8080;
```

---

## 5. java 中的 Math.round(-1.5) 等于多少？

### 答案：
**Math.round(-1.5) = -1**

### 规则说明：
```java
// round() 采用"四舍五入，向正无穷方向取整"
Math.round(1.5);   // 2
Math.round(-1.5);  // -1  （注意！不是-2）
Math.round(1.4);   // 1
Math.round(-1.4);  // -1
Math.round(1.6);   // 2
Math.round(-1.6);  // -2
```

### 原理：
- round(x) = floor(x + 0.5)
- 对于负数：round(-1.5) = floor(-1.0) = -1

---

## 6. String 属于基础的数据类型吗？

### 答案：
**不属于**。String是**引用类型**，不是基本数据类型。

### Java的8种基本数据类型：
```java
// 数值类型
byte    // 8位有符号整数
short   // 16位有符号整数
int     // 32位有符号整数
long    // 64位有符号整数
float   // 32位浮点数
double  // 64位浮点数

// 字符类型
char    // 16位Unicode字符

// 布尔类型
boolean // true/false
```

### String的特点：
```java
String str = "hello";  // 引用类型
str.length();          // 可以调用方法
str = null;            // 可以为null

// 基本类型对比
int num = 10;          // 值类型
// num.length();       // ❌ 编译错误
// int num = null;     // ❌ 编译错误
```

---

## 7. java 中操作字符串都有哪些类？它们之间有什么区别？

### 答案：
主要有三个类：**String、StringBuffer、StringBuilder**

### 对比表格：

| 特性 | String | StringBuffer | StringBuilder |
|------|--------|--------------|---------------|
| 可变性 | 不可变 | 可变 | 可变 |
| 线程安全 | 安全 | 安全（同步） | 不安全 |
| 性能 | 较低 | 较低（锁开销） | 较高 |
| 使用场景 | 少量操作 | 多线程环境 | 单线程环境 |

### 代码示例：
```java
// String - 不可变
String str = "hello";
str = str + " world";  // 创建新对象，原对象不变

// StringBuilder - 可变，高性能
StringBuilder sb = new StringBuilder("hello");
sb.append(" world");   // 原地修改
String result = sb.toString();

// StringBuffer - 可变，线程安全
StringBuffer sbf = new StringBuffer("hello");
sbf.append(" world");
```

### 性能对比：
```java
// 性能：StringBuilder > StringBuffer > String
long start = System.currentTimeMillis();
StringBuilder sb = new StringBuilder();
for (int i = 0; i < 10000; i++) {
    sb.append("a");
}
// StringBuilder: 约2ms
// StringBuffer: 约5ms
// String: 约500ms
```

---

## 8. String str="i"与 String str=new String("i")一样吗？

### 答案：
**不一样**，内存分配方式不同。

### 区别说明：

```java
// 方式1：字面量声明
String s1 = "i";
String s2 = "i";
System.out.println(s1 == s2);  // true（指向字符串常量池同一对象）

// 方式2：new创建
String s3 = new String("i");
String s4 = new String("i");
System.out.println(s3 == s4);  // false（堆中两个不同对象）
System.out.println(s1 == s3);  // false（不同内存区域）
```

### 内存结构：
```
┌─────────────────┐
│  字符串常量池    │
│  ┌───────────┐  │
│  │  "i"      │◄─┼── s1, s2 指向这里
│  └───────────┘  │
└─────────────────┘
        │
        │ 引用
        ↓
┌─────────────────┐
│      堆内存      │
│  ┌───────────┐  │
│  │ String对象│◄─┼── s3
│  │ value="i" │  │
│  └───────────┘  │
│  ┌───────────┐  │
│  │ String对象│◄─┼── s4
│  │ value="i" │  │
│  └───────────┘  │
└─────────────────┘
```

---

## 9. 如何将字符串反转？

### 答案：
有多种方法可以实现字符串反转。

### 方法1：使用StringBuilder（推荐）
```java
String str = "hello";
String reversed = new StringBuilder(str).reverse().toString();
System.out.println(reversed);  // "olleh"
```

### 方法2：使用字符数组
```java
public static String reverse(String str) {
    char[] chars = str.toCharArray();
    int left = 0, right = chars.length - 1;

    while (left < right) {
        char temp = chars[left];
        chars[left] = chars[right];
        chars[right] = temp;
        left++;
        right--;
    }
    return new String(chars);
}
```

### 方法3：递归方式
```java
public static String reverseRecursive(String str) {
    if (str.length() <= 1) {
        return str;
    }
    return reverseRecursive(str.substring(1)) + str.charAt(0);
}
```

### 性能对比：
- **StringBuilder**：最快（O(n)）
- **字符数组**：次快（O(n)）
- **递归**：较慢（O(n²)，且有栈溢出风险）

---

## 10. String 类的常用方法都有那些？

### 答案：

### 字符判断类
```java
String str = "Hello World";

str.length();           // 返回字符串长度
str.isEmpty();          // 是否为空
str.charAt(0);          // 返回指定位置字符：'H'
str.contains("World");  // 是否包含子串：true
str.startsWith("Hello");// 是否以指定前缀开始：true
str.endsWith("World");  // 是否以指定后缀结束：true
```

### 查找替换类
```java
str.indexOf("o");       // 返回首次出现位置：4
str.lastIndexOf("o");   // 返回最后出现位置：7
str.substring(0, 5);    // 截取子串："Hello"
str.replace("o", "a");  // 替换："Hallo Warld"
str.replaceAll("\\s", "");//替换所有空格
```

### 转换类
```java
str.toLowerCase();      // 转小写："hello world"
str.toUpperCase();      // 转大写："HELLO WORLD"
str.trim();             // 去除首尾空格
str.split(" ");         // 分割：["Hello", "World"]
```

### 其他常用方法
```java
String.valueOf(123);    // 转为字符串："123"
str.getBytes();         // 转为字节数组
str.toCharArray();      // 转为字符数组
str.equals("Hello");    // 内容比较
str.compareTo("Hello"); // 字典序比较
```

---

## 11. 抽象类必须要有抽象方法吗？

### 答案：
**不一定**。抽象类可以没有抽象方法。

### 代码示例：
```java
// ✅ 没有抽象方法的抽象类
public abstract class Animal {
    public void sleep() {
        System.out.println("睡觉");
    }

    public void eat() {
        System.out.println("吃饭");
    }
}

// 有抽象方法的抽象类
public abstract class Bird extends Animal {
    public abstract void fly();  // 抽象方法
}
```

### 为什么这样设计？
- 抽象类不能被实例化，即使没有抽象方法
- 用于标记该类只能被继承，不能直接创建对象
- 提供部分实现，强制用户通过子类使用

---

## 12. 普通类和抽象类有哪些区别？

### 答案：

### 主要区别：

| 特性 | 普通类 | 抽象类 |
|------|--------|--------|
| 实例化 | 可以直接创建对象 | 不能直接创建对象 |
| 抽象方法 | 不能有抽象方法 | 可以有抽象方法 |
| 继承 | 可选继承 | 必须被继承才有意义 |
| 修饰符 | 无特殊要求 | 必须用abstract修饰 |

### 代码对比：
```java
// 普通类
public class Dog {
    public void bark() {
        System.out.println("汪汪");
    }
}

// 抽象类
public abstract class Animal {
    // 具体方法
    public void sleep() {
        System.out.println("睡觉");
    }

    // 抽象方法（无实现）
    public abstract void move();
}
```

### 使用场景：
```java
// 普通类 - 直接使用
Dog dog = new Dog();
dog.bark();

// 抽象类 - 必须通过子类
Animal animal = new Animal() {  // 匿名内部类
    @Override
    public void move() {
        System.out.println("跑");
    }
};
```

---

## 13. 抽象类能使用 final 修饰吗？

### 答案：
**不能**。这两个修饰符是互斥的。

### 原因分析：
```java
// ❌ 编译错误
public final abstract class Animal {
    // 抽象类：设计用来被继承
    // final类：不能被继承
    // 两者矛盾！
}
```

### 矛盾点：
- **abstract**：必须被继承才能使用
- **final**：不能被继承

### 相关规则：
```java
// ✅ 抽象方法不能用final修饰
public abstract class Animal {
    // ❌ 编译错误
    // public final abstract void move();

    // ✅ 正确：抽象方法必须被重写
    public abstract void move();
}
```

---

## 14. 接口和抽象类有什么区别？

### 答案：

### 核心区别对比：

| 特性 | 接口 | 抽象类 |
|------|------|--------|
| 继承关系 | 多重实现（可实现多个） | 单继承（只能继承一个） |
| 方法 | 默认抽象（Java 8+可有默认方法） | 可有抽象/具体方法 |
| 变量 | 只能有public static final常量 | 可有各种类型的成员变量 |
| 构造器 | 不能有 | 可以有 |
| 访问修饰符 | 默认public | 可用任意修饰符 |

### 代码示例：

```java
// 接口
public interface Flyable {
    // 变量默认是：public static final
    int MAX_SPEED = 100;

    // 方法默认是：public abstract
    void fly();

    // Java 8+ 默认方法
    default void glide() {
        System.out.println("滑翔");
    }
}

// 抽象类
public abstract class Bird {
    // 成员变量
    protected String name;

    // 构造器
    public Bird(String name) {
        this.name = name;
    }

    // 具体方法
    public void eat() {
        System.out.println("吃虫子");
    }

    // 抽象方法
    public abstract void sing();
}

// 实现类
public class Sparrow extends Bird implements Flyable {
    public Sparrow() {
        super("麻雀");
    }

    @Override
    public void fly() {
        System.out.println("麻雀飞");
    }

    @Override
    public void sing() {
        System.out.println("叽叽喳喳");
    }
}
```

### 使用原则：
- **接口**：定义规范、能力（如Flyable、Serializable）
- **抽象类**：代码复用、模板模式（如AbstractList）

---

## 15. java 中 IO 流分为几种？

### 答案：
Java IO流可以从多个维度分类。

### 分类1：按流向
```java
// 输入流 - 从数据源读取数据
InputStream  (字节输入流)
Reader       (字符输入流)

// 输出流 - 向目标写入数据
OutputStream (字节输出流)
Writer       (字符输出流)
```

### 分类2：按数据单元
```java
// 字节流 - 处理二进制数据（8位）
InputStream / OutputStream

// 字符流 - 处理文本数据（16位Unicode）
Reader / Writer
```

### 分类3：按功能
```java
// 节点流 - 直接操作数据源
FileInputStream, FileOutputStream

// 处理流 - 包装节点流，提供额外功能
BufferedInputStream, DataInputStream
```

### 流的体系结构：
```
┌─────────────────────────────────────┐
│            字节流 (InputStream)      │
│  ├─ FileInputStream                  │
│  ├─ BufferedInputStream              │
│  ├─ DataInputStream                 │
│  └─ ObjectInputStream               │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│            字符流 (Reader)           │
│  ├─ FileReader                      │
│  ├─ BufferedReader                  │
│  └─ StringReader                    │
└─────────────────────────────────────┘
```

---

## 16. BIO、NIO、AIO 有什么区别？⭐

### 答案：

### 对比表格：

| 特性 | BIO | NIO | AIO |
|------|-----|-----|-----|
| 全称 | Blocking IO | Non-blocking IO | Asynchronous IO |
| 模型 | 同步阻塞 | 同步非阻塞 | 异步非阻塞 |
| 线程 | 每连接一线程 | 单线程多连接 | 回调机制 |
| 复杂度 | 简单 | 较复杂 | 复杂 |
| 适用场景 | 连接数少 | 高并发 | 高并发且操作耗时 |

### 详细说明：

#### 1. BIO（阻塞IO）
```java
// 传统BIO - 一个连接一个线程
ServerSocket server = new ServerSocket(8080);
while (true) {
    Socket socket = server.accept();  // 阻塞等待连接
    new Thread(() -> {
        try {
            BufferedReader reader = new BufferedReader(
                new InputStreamReader(socket.getInputStream())
            );
            String line = reader.readLine();  // 阻塞读取
            System.out.println(line);
        } catch (IOException e) {
            e.printStackTrace();
        }
    }).start();
}
```

#### 2. NIO（非阻塞IO）
```java
// NIO - 选择器+通道
Selector selector = Selector.open();
ServerSocketChannel server = ServerSocketChannel.open();
server.configureBlocking(false);
server.register(selector, SelectionKey.OP_ACCEPT);

while (true) {
    selector.select();  // 非阻塞，有事件才返回
    Set<SelectionKey> keys = selector.selectedKeys();
    for (SelectionKey key : keys) {
        if (key.isAcceptable()) {
            // 处理连接
        }
        if (key.isReadable()) {
            // 处理读取
        }
    }
}
```

#### 3. AIO（异步IO）
```java
// AIO - 回调机制
AsynchronousServerSocketChannel server =
    AsynchronousServerSocketChannel.open();
server.accept(null, new CompletionHandler<AsynchronousSocketChannel, Void>() {
    @Override
    public void completed(AsynchronousSocketChannel result, Void attachment) {
        // 连接成功的回调
        server.accept(null, this);  // 继续接受下一个连接
    }

    @Override
    public void failed(Throwable exc, Void attachment) {
        // 失败的回调
    }
});
```

### 选择建议：
- **BIO**：简单应用，连接数少
- **NIO**：高并发，性能要求高
- **AIO**：真正异步，复杂业务

---

## 17. Files的常用方法都有哪些？

### 答案：
Files是Java 7+提供的工具类，用于简化文件操作。

### 文件判断类
```java
Path path = Paths.get("test.txt");

Files.exists(path);           // 文件是否存在
Files.isDirectory(path);      // 是否为目录
Files.isRegularFile(path);    // 是否为普通文件
Files.isReadable(path);       // 是否可读
Files.isWritable(path);       // 是否可写
Files.isHidden(path);         // 是否隐藏
```

### 文件创建删除
```java
// 创建文件
Path file = Files.createFile(Paths.get("new.txt"));

// 创建目录
Path dir = Files.createDirectory(Paths.get("newdir"));
Path dirs = Files.createDirectories(Paths.get("a/b/c"));

// 创建临时文件
Path temp = Files.createTempFile("prefix", ".tmp");

// 删除
Files.delete(path);           // 文件不存在会抛异常
Files.deleteIfExists(path);   // 文件不存在不抛异常
```

### 文件复制移动
```java
// 复制文件
Path source = Paths.get("source.txt");
Path target = Paths.get("target.txt");
Files.copy(source, target);

// 覆盖复制
Files.copy(source, target, StandardCopyOption.REPLACE_EXISTING);

// 移动文件
Files.move(source, target);

// 移动并覆盖
Files.move(source, target, StandardCopyOption.REPLACE_EXISTING);
```

### 文件读写
```java
// 读取所有字节
byte[] bytes = Files.readAllBytes(Paths.get("data.txt"));

// 读取所有行
List<String> lines = Files.readAllLines(Paths.get("data.txt"));

// 写入字节
Files.write(Paths.get("out.txt"), "Hello".getBytes());

// 写入行
List<String> content = Arrays.asList("Line1", "Line2");
Files.write(Paths.get("out.txt"), content);

// 使用Stream读取大文件
try (Stream<String> stream = Files.lines(Paths.get("large.txt"))) {
    stream.forEach(line -> System.out.println(line));
}
```

### 文件属性
```java
// 获取文件大小
long size = Files.size(path);

// 获取最后修改时间
FileTime time = Files.getLastModifiedTime(path);

// 设置文件权限
Files.setPosixFilePermissions(path,
    PosixFilePermissions.fromString("rw-rw-r--"));

// 获取文件所有者
UserPrincipal owner = Files.getOwner(path);
```

### 文件遍历
```java
// 遍历目录
Files.walkFileTree(Paths.get("/folder"), new SimpleFileVisitor<Path>() {
    @Override
    public FileVisitResult visitFile(Path file, BasicFileAttributes attrs) {
        System.out.println("访问文件: " + file);
        return FileVisitResult.CONTINUE;
    }

    @Override
    public FileVisitResult preVisitDirectory(Path dir, BasicFileAttributes attrs) {
        System.out.println("进入目录: " + dir);
        return FileVisitResult.CONTINUE;
    }
});

// 简单遍历
try (Stream<Path> paths = Files.walk(Paths.get("/folder"))) {
    paths.filter(Files::isRegularFile)
         .forEach(System.out::println);
}
```

### 实用示例
```java
// 监控文件变化
Path dir = Paths.get("/watch");
WatchService watchService = FileSystems.getDefault().newWatchService();
dir.register(watchService,
    StandardWatchEventKinds.ENTRY_CREATE,
    StandardWatchEventKinds.ENTRY_DELETE,
    StandardWatchEventKinds.ENTRY_MODIFY);

WatchKey key;
while ((key = watchService.take()) != null) {
    for (WatchEvent<?> event : key.pollEvents()) {
        System.out.println("事件: " + event.kind() + ", 文件: " + event.context());
    }
    key.reset();
}
```

---

## 总结

本文涵盖了Java基础的17个核心问题，包括：
- 基本概念（JDK/JRE、数据类型）
- 字符串处理（String、StringBuffer、StringBuilder）
- 面向对象（抽象类、接口、final）
- IO操作（流分类、BIO/NIO/AIO、Files工具）

掌握这些基础知识对Java开发至关重要！
