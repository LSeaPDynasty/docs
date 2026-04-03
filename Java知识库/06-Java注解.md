# Java 注解（Annotation）

## 1. 什么是注解？

### 答案：

注解（Annotation）是 Java 5 引入的一种**元数据机制**，它提供了一种结构化的方式来为代码添加额外信息。

**核心特点：**
- 注解不会直接影响代码的执行逻辑
- 可以被编译器、注解处理器或其他工具读取和处理
- 用于标记、配置、代码生成等场景

**生活比喻：**
```
想象你在看书时做的标记：
- 📌 书签：标记看到哪页了（@Override 标记重写）
- 🏷️ 便签：记录重要信息（@Deprecated 标记过时）
- ✏️ 批注：说明如何处理（@SuppressWarnings 抑制警告）
```

---

## 2. 注解和注释有什么区别？

### 答案：

| 特性 | 注解（Annotation） | 注释（Comment） |
|------|------------------|----------------|
| 格式 | `@AnnotationName` | `//` 或 `/* */` |
| 编译期 | ✅ 会编译到class文件 | ❌ 编译时丢弃 |
| 运行期 | ✅ 可通过反射读取 | ❌ 无法读取 |
| 用途 | 标记、配置、代码生成 | 说明、文档 |
| 示例 | `@Override` | `// 这是重写方法` |

### 代码示例：

```java
// 注释 - 给人看的
// 这个方法重写了父类的toString方法
@Override  // 注解 - 给编译器、工具看的
public String toString() {
    return "Hello";
}

// 编译后：
// - 注释被丢弃
// - @Override 保留在 class 文件中
```

---

## 3. Java 内置注解有哪些？

### 答案：

### 3.1 编译时注解

```java
// @Override - 检查是否真的重写了父类方法
@Override
public String toString() {
    return super.toString();
}

// 如果写错方法名，编译器会报错：
// @Override
// public String tostring() {  // ❌ 编译错误：方法不存在
//     return "";
// }

// @Deprecated - 标记过时的方法
@Deprecated
public void oldMethod() {
    // 不建议使用的方法，但还能用
}

// 使用时会收到警告：
myObject.oldMethod();  // ⚠️ 警告：oldMethod已过时

// @SuppressWarnings - 抑制编译警告
@SuppressWarnings("unchecked")
public void methodWithWarning() {
    List list = new ArrayList();  // 没有泛型，正常会有警告
    list.add("item");              // 但加上注解后就没了警告
}

// @SafeVarargs - 堆污染警告（Java 7+）
@SafeVarargs
public final void safeVarargsMethod(String... strings) {
    // 可变参数方法，抑制堆污染警告
}
```

### 3.2 函数式接口注解

```java
// @FunctionalInterface - 函数式接口（Java 8+）
@FunctionalInterface
public interface MyFunctionalInterface {
    void doSomething();

    // ✅ 可以有 Object 的方法
    boolean equals(Object obj);

    // ✅ 可以有 default 方法
    default void doDefault() {
        System.out.println("default");
    }

    // ❌ 只能有一个抽象方法，多了会报错
    // void doAnotherThing();
}
```

### 内置注解总结表

| 注解 | 作用范围 | 使用场景 |
|------|---------|----------|
| `@Override` | 方法 | 重写父类或接口方法 |
| `@Deprecated` | 类、方法、字段 | 标记过时的API |
| `@SuppressWarnings` | 类、方法、字段、变量 | 抑制编译警告 |
| `@SafeVarargs` | 方法 | 可变参数方法 |
| `@FunctionalInterface` | 接口 | 标记函数式接口 |

---

## 4. 元注解有哪些？各自作用是什么？

### 答案：

元注解是**用于定义注解的注解**，Java 提供了 6 种元注解。

### 4.1 @Retention - 定义注解的保留策略

```java
// SOURCE - 源码级别，编译时丢弃
@Retention(RetentionPolicy.SOURCE)
public @interface SourceAnnotation {
}
// 用途：编译时检查，如 @Override

// CLASS - 编译到class文件，运行时不可见（默认）
@Retention(RetentionPolicy.CLASS)
public @interface ClassAnnotation {
}
// 用途：编译时处理，如字节码增强

// RUNTIME - 运行时可见，可通过反射读取
@Retention(RetentionPolicy.RUNTIME)
public @interface RuntimeAnnotation {
}
// 用途：运行时处理，如 Spring 的 @Component
```

**保留策略对比：**

```
┌─────────────┬────────┬────────┬────────┐
│   时机      │ SOURCE │ CLASS  │ RUNTIME│
├─────────────┼────────┼────────┼────────┤
│ 源码中      │   ✅   │   ✅   │   ✅   │
│ class文件中 │   ❌   │   ✅   │   ✅   │
│ 运行时      │   ❌   │   ❌   │   ✅   │
│ 反射读取    │   ❌   │   ❌   │   ✅   │
└─────────────┴────────┴────────┴────────┘
```

### 4.2 @Target - 定义注解的使用目标

```java
// TYPE - 类、接口、枚举
@Target(ElementType.TYPE)
public @interface ClassAnnotation {
}

// FIELD - 字段（包括枚举常量）
@Target(ElementType.FIELD)
public @interface FieldAnnotation {
}

// METHOD - 方法
@Target(ElementType.METHOD)
public @interface MethodAnnotation {
}

// PARAMETER - 参数
@Target(ElementType.PARAMETER)
public @interface ParamAnnotation {
}

// CONSTRUCTOR - 构造器
@Target(ElementType.CONSTRUCTOR)
public @interface ConstructorAnnotation {
}

// LOCAL_VARIABLE - 局部变量
@Target(ElementType.LOCAL_VARIABLE)
public @interface LocalVariableAnnotation {
}

// ANNOTATION_TYPE - 注解类型
@Target(ElementType.ANNOTATION_TYPE)
public @interface MetaAnnotation {
}

// PACKAGE - 包
@Target(ElementType.PACKAGE)
public @interface PackageAnnotation {
}

// TYPE_PARAMETER - 类型参数（Java 8+）
@Target(ElementType.TYPE_PARAMETER)
public @interface TypeParamAnnotation {
}

// TYPE_USE - 类型使用（Java 8+）
@Target(ElementType.TYPE_USE)
public @interface TypeUseAnnotation {
}
```

**实际使用示例：**

```java
// TYPE_USE 的强大之处
public class TypeUseDemo {
    // 在基本类型上
    private @NotNull String name;

    // 在泛型上
    List<@NotNull String> names;

    // 在数组上
    String @NotNull [] array;

    // 在继承上
    class MyClass extends @NotNull Object {}

    // 在异常上
    void method() throws @NotNull Exception {}
}
```

### 4.3 @Documented - 标记注解将被包含在 Javadoc 中

```java
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.TYPE)
@Documented  // 生成 Javadoc 时会包含此注解
public @interface Version {
    String value();
}

/**
 * 用户服务类
 * @version 1.0  ← 会出现在 Javadoc 中
 */
@Version("1.0")
public class UserService {
}
```

### 4.4 @Inherited - 标记注解可以被继承

```java
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.TYPE)
@Inherited  // ✅ 允许子类继承
public @interface InheritedAnnotation {
    String value() default "";
}

@InheritedAnnotation(value = "Parent")
public class ParentClass {
}

// 子类会继承父类的 @Inherited 注解
public class ChildClass extends ParentClass {
}

public static void main(String[] args) {
    // 子类可以获取父类的 @Inherited 注解
    InheritedAnnotation annotation =
        ChildClass.class.getAnnotation(InheritedAnnotation.class);
    System.out.println(annotation.value()); // 输出: Parent

    // ⚠️ 注意：只对类注解有效，对方法和字段无效
}
```

### 4.5 @Repeatable - 标记注解可重复使用（Java 8+）

```java
// 第一步：定义容器注解
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.TYPE)
public @interface Schedules {
    Schedule[] value();
}

// 第二步：定义可重复注解
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.TYPE)
@Repeatable(Schedules.class)  // ✅ 标记可重复
public @interface Schedule {
    String time();
    String day();
}

// 使用：可以多次使用同一注解
@Schedule(time = "10:00", day = "Monday")
@Schedule(time = "14:00", day = "Wednesday")
@Schedule(time = "16:00", day = "Friday")
public class Meeting {
}

public static void main(String[] args) {
    // 方式1：直接获取
    Schedule[] schedules =
        Meeting.class.getAnnotationsByType(Schedule.class);
    for (Schedule s : schedules) {
        System.out.println(s.day() + " " + s.time());
    }

    // 方式2：通过容器获取
    Schedules container =
        Meeting.class.getAnnotation(Schedules.class);
    for (Schedule s : container.value()) {
        System.out.println(s.day() + " " + s.time());
    }
}
```

### 元注解总结表

| 元注解 | 作用 | 使用场景 |
|--------|------|----------|
| `@Retention` | 定义注解保留策略 | SOURCE/CLASS/RUNTIME |
| `@Target` | 定义注解使用目标 | TYPE/FIELD/METHOD 等 |
| `@Documented` | 包含在 Javadoc 中 | 需要文档化的注解 |
| `@Inherited` | 允许子类继承 | 类级别的配置注解 |
| `@Repeatable` | 允许重复使用 | 多次标记同一元素 |

---

## 5. 如何自定义注解？

### 答案：

### 5.1 基本语法

```java
// 定义注解的格式：
public @interface 注解名 {
    // 注解元素（类似方法）
    类型 元素名() default 默认值;
}
```

**完整示例：**

```java
// 定义一个日志注解
@Retention(RetentionPolicy.RUNTIME)  // 运行时可用
@Target({ElementType.TYPE, ElementType.METHOD})  // 可用在类和方法上
@Documented  // 包含在文档中
public @interface LogExecutionTime {
    // 注解元素
    String category() default "GENERAL";  // 分类
    int threshold() default 1000;         // 阈值（毫秒）
    String description() default "";      // 描述
    Level level() default Level.INFO;     // 日志级别

    enum Level {
        DEBUG, INFO, WARN, ERROR
    }
}
```

### 5.2 使用自定义注解

```java
// 方式1：使用默认值
@LogExecutionTime
public class UserService {
}

// 方式2：指定部分值
@LogExecutionTime(threshold = 500)
public class OrderService {
}

// 方式3：指定所有值
@LogExecutionTime(
    category = "DATABASE",
    threshold = 2000,
    description = "数据库操作",
    level = LogExecutionTime.Level.WARN
)
public class DatabaseService {
}

// 在方法上使用
public class UserController {

    @LogExecutionTime(category = "API", threshold = 3000)
    public void getUser(String userId) {
        // 方法实现
    }
}
```

### 5.3 注解元素的类型约束

```java
public @interface ValidAnnotation {
    // ✅ 允许的类型

    // 基本类型
    int intValue();
    long longValue();
    double doubleValue();
    boolean booleanValue();

    // String
    String stringValue();

    // Class
    Class<?> clazz();

    // 枚举
    Status enumValue();

    // 注解
    AuthorInfo authorInfo();

    // 数组（包括上面的所有类型）
    String[] stringArray();
    int[] intArray();
    Class<?>[] classArray();

    // ❌ 不允许的类型

    // 不支持对象类型
    // Object objectValue();

    // 不支持集合
    // List<String> list();

    // 不支持 Map
    // Map<String, String> map();

    enum Status {
        ACTIVE, INACTIVE
    }
}
```

### 5.4 特殊注解元素：value

```java
// 如果注解中有一个名为 value 的元素
// 并且其他元素都有默认值
// 那么在使用时可以省略元素名

@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
public @interface Test {
    String value();              // 特殊：可以省略名称
    int timeout() default 5000;  // 有默认值
}

// 使用示例：
@Test("测试登录功能")        // ✅ 简写形式
public void testLogin() {
}

@Test(value = "测试登录功能") // ✅ 完整形式
public void testLogin() {
}

@Test(value = "测试", timeout = 10000)  // ✅ 多个元素
public void testWithTimeout() {
}
```

### 5.5 注解元素的默认值

```java
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.TYPE)
public @interface Config {
    // 必须提供默认值或在使用时指定
    String name() default "default";    // ✅ 有默认值
    int port();                          // ❌ 没有默认值，使用时必须指定
    boolean enabled() default true;      // ✅ 有默认值

    // ⚠️ 注意：
    // 1. 基本类型的默认值不能是 null
    // String str() default null;  // ❌ 编译错误

    // 2. 数组默认值用空数组
    String[] tags() default {};          // ✅ 正确

    // 3. 非 null 的默认值
    String str() default "";             // ✅ 正确
}
```

---

## 6. 注解的底层实现原理是什么？

### 答案：

### 6.1 注解的本质

```java
// 定义注解
public @interface Simple {
    String value();
}

// 编译后，注解被编译器转换为接口：
//
// 编译器生成的实际代码（简化版）：
public interface Simple extends java.lang.annotation.Annotation {
    String value();

    // 继承自 Annotation 接口的方法：
    // Class<? extends Annotation> annotationType();
    // boolean equals(Object obj);
    // int hashCode();
    // String toString();
}
```

**关键点：**
1. 所有注解都隐式继承 `java.lang.annotation.Annotation` 接口
2. 注解在编译后成为接口
3. 注解元素成为接口方法

### 6.2 注解的存储结构

```java
// 在 Class 文件中，注解信息存储在：
// - RuntimeVisibleAnnotations: 运行时可见的注解
// - RuntimeInvisibleAnnotations: 运行时不可见的注解

// 示例：
@MyAnnotation(id = 1, value = "Test")
public class MyClass {
}

// 编译后的 class 文件结构（简化）：
// MyClass.class:
//   RuntimeVisibleAnnotations:
//     - MyAnnotation:
//         - id: 1
//         - value: "Test"
```

### 6.3 注解的动态代理机制

```java
// 注解实例通过动态代理创建
// JDK 使用 Proxy.newProxyInstance() 创建注解的代理对象

// 简化的代理实现原理
public class AnnotationProxy implements InvocationHandler {
    private Map<String, Object> values;  // 注解元素的值

    public AnnotationProxy(Map<String, Object> values) {
        this.values = values;
    }

    @Override
    public Object invoke(Object proxy, Method method, Object[] args) {
        String name = method.getName();

        // 特殊方法处理
        if (name.equals("annotationType")) {
            return getAnnotationType();
        }
        if (name.equals("toString")) {
            return toString();
        }
        if (name.equals("hashCode")) {
            return hashCode();
        }
        if (name.equals("equals")) {
            return equals(args[0]);
        }

        // 注解元素值：从 Map 中获取
        return values.get(name);
    }
}

// 实际使用：
@MyAnnotation(id = 1, value = "Test")
public class MyClass {
}

public static void main(String[] args) {
    MyAnnotation annotation =
        MyClass.class.getAnnotation(MyAnnotation.class);

    // 调用 annotation.value() 时：
    // 1. 实际调用的是代理对象的 invoke 方法
    // 2. 代理从 Map 中获取 "value" 对应的值
    // 3. 返回 "Test"

    System.out.println(annotation.value());  // "Test"
    System.out.println(annotation.id());     // 1
}
```

### 6.4 通过反射读取注解

```java
// 反射 API 读取注解
public class AnnotationReader {
    public static void main(String[] args) throws Exception {
        Class<MyClass> clazz = MyClass.class;

        // 方式1：检查是否有注解
        if (clazz.isAnnotationPresent(MyAnnotation.class)) {
            System.out.println("类有 @MyAnnotation 注解");
        }

        // 方式2：获取指定注解
        MyAnnotation annotation =
            clazz.getAnnotation(MyAnnotation.class);
        if (annotation != null) {
            System.out.println("ID: " + annotation.id());
            System.out.println("Value: " + annotation.value());
        }

        // 方式3：获取所有注解
        Annotation[] annotations = clazz.getAnnotations();
        for (Annotation ann : annotations) {
            System.out.println("注解: " +
                ann.annotationType().getSimpleName());
        }

        // 方式4：获取方法的注解
        Method method = clazz.getMethod("myMethod");
        if (method.isAnnotationPresent(MyAnnotation.class)) {
            MyAnnotation methodAnnotation =
                method.getAnnotation(MyAnnotation.class);
            System.out.println("方法注解: " +
                methodAnnotation.value());
        }

        // 方式5：获取字段的注解
        Field field = clazz.getDeclaredField("myField");
        if (field.isAnnotationPresent(MyAnnotation.class)) {
            MyAnnotation fieldAnnotation =
                field.getAnnotation(MyAnnotation.class);
            System.out.println("字段注解: " +
                fieldAnnotation.value());
        }
    }
}
```

### 6.5 注解处理的完整流程

```
┌─────────────────────────────────────────────────┐
│ 1. 源码阶段                                      │
│    @MyAnnotation(value = "test")                │
│    public class MyClass {}                      │
└─────────────────────────────────────────────────┘
            ↓
┌─────────────────────────────────────────────────┐
│ 2. 编译阶段                                      │
│    - 编译器解析注解                              │
│    - 生成 Annotation 接口                       │
│    - 将注解信息写入 class 文件                  │
└─────────────────────────────────────────────────┘
            ↓
┌─────────────────────────────────────────────────┐
│ 3. class 文件                                    │
│    RuntimeVisibleAnnotations:                   │
│      - MyAnnotation                             │
│          - value = "test"                       │
└─────────────────────────────────────────────────┘
            ↓
┌─────────────────────────────────────────────────┐
│ 4. 类加载阶段                                    │
│    - JVM 读取 class 文件                        │
│    - 解析注解信息                               │
│    - 创建注解的代理对象                         │
└─────────────────────────────────────────────────┘
            ↓
┌─────────────────────────────────────────────────┐
│ 5. 运行时阶段                                    │
│    - 通过反射读取注解                           │
│    - 调用注解处理器                             │
└─────────────────────────────────────────────────┘
```

---

## 7. 注解有哪些处理方式？

### 答案：

### 7.1 编译时处理（APT - Annotation Processing Tool）

```java
/**
 * 注解处理器示例
 * 用于在编译时生成代码
 */

// 第一步：定义注解
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.SOURCE)  // 源码级别
public @interface GenerateBuilder {
    String builderName() default "Builder";
}

// 第二步：定义注解处理器
@SupportedAnnotationTypes("com.example.GenerateBuilder")
@SupportedSourceVersion(SourceVersion.RELEASE_11)
public class BuilderProcessor extends AbstractProcessor {

    @Override
    public boolean process(Set<? extends TypeElement> annotations,
                          RoundEnvironment roundEnv) {

        // 遍历所有带注解的元素
        for (TypeElement annotation : annotations) {
            for (Element element : roundEnv.getElementsAnnotatedWith(annotation)) {

                // 只处理类
                if (element.getKind() == ElementKind.CLASS) {
                    TypeElement classElement = (TypeElement) element;
                    generateBuilderClass(classElement);
                }
            }
        }
        return true;
    }

    private void generateBuilderClass(TypeElement classElement) {
        // 获取类信息
        String className = classElement.getSimpleName().toString();
        String packageName = processingEnv.getElementUtils()
            .getPackageOf(classElement).toString();

        // 生成 Builder 类代码
        String builderCode = generateBuilderCode(className, packageName);

        // 写入文件
        try {
            JavaFileObject builderFile = processingEnv.getFiler()
                .createSourceFile(packageName + "." + className + "Builder");

            try (PrintWriter out = new PrintWriter(builderFile.openWriter())) {
                out.write(builderCode);
            }
        } catch (IOException e) {
            processingEnv.getMessager().printMessage(
                Diagnostic.Kind.ERROR,
                "Failed to generate builder: " + e.getMessage()
            );
        }
    }

    private String generateBuilderCode(String className, String packageName) {
        return "package " + packageName + ";\n\n" +
               "public class " + className + "Builder {\n" +
               "    private " + className + " instance = new " + className + "();\n\n" +
               "    public " + className + " build() {\n" +
               "        return instance;\n" +
               "    }\n" +
               "}\n";
    }
}

// 第三步：使用注解
@GenerateBuilder
public class User {
    private String name;
    private int age;
}

// 第四步：编译时自动生成 Builder 类
// 编译后自动生成：UserBuilder.java
```

**实际案例：Lombok 原理**

```java
// Lombok 的 @Data 注解
@Data  // 自动生成 getter、setter、equals、hashCode、toString
public class User {
    private String name;
    private int age;
}

// 编译后 Lombok 自动生成的代码（简化）：
public class User {
    private String name;
    private int age;

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getAge() {
        return age;
    }

    public void setAge(int age) {
        this.age = age;
    }

    @Override
    public boolean equals(Object o) {
        // equals 实现
    }

    @Override
    public int hashCode() {
        // hashCode 实现
    }

    @Override
    public String toString() {
        return "User(name=" + name + ", age=" + age + ")";
    }
}
```

### 7.2 运行时处理（反射）

```java
/**
 * 运行时注解处理器
 * 类似 Spring 的依赖注入
 */

// 定义注解
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.FIELD)
public @interface Autowired {
}

@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.TYPE)
public @interface Component {
    String value() default "";
}

// 使用注解
@Component("userService")
public class UserService {

    @Autowired
    private UserRepository userRepository;

    public void createUser(String username) {
        userRepository.save(username);
    }
}

// 简单的依赖注入容器
public class DIContainer {
    private Map<String, Object> beans = new HashMap<>();

    // 扫描并注册 Bean
    public void scanPackage(String packageName) throws Exception {
        // 扫描包下的所有类
        Reflections reflections = new Reflections(packageName);

        // 找到带 @Component 的类
        Set<Class<?>> componentClasses = reflections.getTypesAnnotatedWith(Component.class);

        for (Class<?> clazz : componentClasses) {
            // 获取 @Component 注解
            Component component = clazz.getAnnotation(Component.class);
            String beanName = component.value();

            if (beanName.isEmpty()) {
                beanName = clazz.getSimpleName();
                beanName = Character.toLowerCase(beanName.charAt(0)) +
                          beanName.substring(1);
            }

            // 创建实例
            Object instance = clazz.getDeclaredConstructor().newInstance();
            beans.put(beanName, instance);

            // 注入依赖
            injectDependencies(instance);
        }
    }

    // 依赖注入
    private void injectDependencies(Object instance) throws Exception {
        Class<?> clazz = instance.getClass();

        // 遍历所有字段
        for (Field field : clazz.getDeclaredFields()) {
            if (field.isAnnotationPresent(Autowired.class)) {
                // 查找依赖的 Bean
                Class<?> fieldType = field.getType();
                Object dependency = findBean(fieldType);

                if (dependency != null) {
                    field.setAccessible(true);
                    field.set(instance, dependency);
                }
            }
        }
    }

    // 查找 Bean
    private Object findBean(Class<?> type) {
        for (Object bean : beans.values()) {
            if (type.isInstance(bean)) {
                return bean;
            }
        }
        return null;
    }

    // 获取 Bean
    public <T> T getBean(Class<T> type) {
        for (Object bean : beans.values()) {
            if (type.isInstance(bean)) {
                return type.cast(bean);
            }
        }
        return null;
    }

    public static void main(String[] args) throws Exception {
        DIContainer container = new DIContainer();
        container.scanPackage("com.example");

        // 获取 UserService
        UserService userService = container.getBean(UserService.class);
        // userRepository 已经自动注入
    }
}
```

### 7.3 字节码增强

```java
/**
 * 字节码增强处理注解
 * 使用 ASM 或 Byte Buddy 修改字节码
 */

// 定义注解
@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
public @interface LogExecution {
    String level() default "INFO";
}

// 使用注解
public class UserService {

    @LogExecution(level = "DEBUG")
    public void createUser(String username) {
        System.out.println("创建用户: " + username);
    }
}

// 使用 Byte Buddy 在类加载时增强字节码
public class LogExecutionAgent {
    public static void premain(String agentArgs, Instrumentation inst) {
        new AgentBuilder.Default()
            .type((target, description, classLoader, module) ->
                target.getDeclaredMethods().stream()
                    .anyMatch(m -> m.isAnnotationPresent(LogExecution.class))
            )
            .transform((builder, type, classLoader, module) ->
                builder.method((method) ->
                    method.isAnnotatedWith(LogExecution.class)
                )
                .intercept(MethodDelegation.to(LogExecutionInterceptor.class))
            )
            .installOn(inst);
    }
}

// 拦截器
public class LogExecutionInterceptor {
    @RuntimeType
    public static Object intercept(@Origin Method method,
                                   @SuperCall Callable<?> callable) throws Exception {
        LogExecution log = method.getAnnotation(LogExecution.class);
        System.out.println("[" + log.level() + "] 开始执行: " + method.getName());

        long start = System.currentTimeMillis();
        try {
            Object result = callable.call();
            long duration = System.currentTimeMillis() - start;
            System.out.println("[" + log.level() + "] 执行完成，耗时: " + duration + "ms");
            return result;
        } catch (Exception e) {
            System.out.println("[" + log.level() + "] 执行失败: " + e.getMessage());
            throw e;
        }
    }
}
```

### 处理方式对比

| 处理方式 | 时机 | 优点 | 缺点 | 应用场景 |
|---------|------|------|------|----------|
| **编译时（APT）** | 编译阶段 | 不影响运行时性能 | 需要重新编译 | Lombok、MapStruct |
| **运行时（反射）** | 运行阶段 | 灵活，可动态处理 | 性能开销 | Spring、Guice |
| **字节码增强** | 类加载时 | 透明，无侵入 | 复杂度高 | Hibernate、事务管理 |

---

## 8. 注解的实际应用场景有哪些？

### 答案：

### 8.1 框架配置（Spring 示例）

```java
// 类级别的注解
@Component           // 通用组件
@Service            // 服务层
@Repository         // 数据访问层
@Controller         // 控制器层
@RestController     // RESTful 控制器
@Configuration      // 配置类

// 依赖注入
@Autowired          // 自动注入
@Qualifier("beanName")  // 指定 Bean 名称
@Value("${property}")    // 注入配置值

// 配置相关
@ConfigurationProperties("app")  // 配置属性绑定
@PropertySource("classpath:app.properties")  // 加载配置文件

// 示例：完整的 Spring 配置
@Configuration
@PropertySource("classpath:database.properties")
public class DatabaseConfig {

    @Value("${db.url}")
    private String url;

    @Value("${db.username}")
    private String username;

    @Bean
    public DataSource dataSource() {
        return new HikariDataSource(url, username, password);
    }
}

@Service
public class UserService {

    @Autowired
    private UserRepository userRepository;

    @Value("${user.max.count:100}")
    private int maxUserCount;
}
```

### 8.2 Web 开发

```java
// 请求映射
@GetMapping("/users")       // GET 请求
@PostMapping("/users")      // POST 请求
@PutMapping("/users/{id}")  // PUT 请求
@DeleteMapping("/users/{id}") // DELETE 请求
@RequestMapping(path = "/users", method = RequestMethod.GET)

// 请求参数
@RequestParam("name") String name           // 查询参数
@PathVariable("id") Long id                 // 路径变量
@RequestBody User user                      // 请求体
@RequestHeader("Authorization") String token  // 请求头
@CookieValue("JSESSIONID") String sessionId   // Cookie

// 示例：RESTful API
@RestController
@RequestMapping("/api/users")
public class UserController {

    @Autowired
    private UserService userService;

    // GET /api/users?page=1&size=10
    @GetMapping
    public Page<User> getUsers(
        @RequestParam(defaultValue = "0") int page,
        @RequestParam(defaultValue = "10") int size
    ) {
        return userService.findAll(page, size);
    }

    // GET /api/users/{id}
    @GetMapping("/{id}")
    public User getUser(@PathVariable Long id) {
        return userService.findById(id);
    }

    // POST /api/users
    @PostMapping
    public User createUser(@RequestBody @Valid User user) {
        return userService.save(user);
    }

    // PUT /api/users/{id}
    @PutMapping("/{id}")
    public User updateUser(
        @PathVariable Long id,
        @RequestBody User user
    ) {
        return userService.update(id, user);
    }

    // DELETE /api/users/{id}
    @DeleteMapping("/{id}")
    public void deleteUser(@PathVariable Long id) {
        userService.deleteById(id);
    }
}
```

### 8.3 数据验证

```java
// Bean Validation 注解
@Null           // 必须为 null
@NotNull        // 必须不为 null
@NotEmpty       // 必须不为空（字符串、集合、数组）
@NotBlank       // 必须不为空白（去除首尾空格后长度大于0）
@Size(min=1, max=10)  // 长度在 1-10 之间
@Min(18)        // 最小值
@Max(100)       // 最大值
@Email          // 邮箱格式
@Pattern(regexp="^[A-Z][a-z]+$")  // 正则表达式
@Past           // 过去的时间
@Future         // 未来的时间
@Positive       // 正数
@Negative       // 负数
@Digits(integer=5, fraction=2)  // 数字格式

// 示例：用户注册验证
public class UserRegistration {

    @NotBlank(message = "用户名不能为空")
    @Size(min = 3, max = 20, message = "用户名长度必须在3-20之间")
    @Pattern(regexp = "^[a-zA-Z0-9_]+$", message = "用户名只能包含字母、数字和下划线")
    private String username;

    @NotBlank(message = "密码不能为空")
    @Size(min = 8, max = 20, message = "密码长度必须在8-20之间")
    @Pattern(regexp = "^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d).+$",
             message = "密码必须包含大小写字母和数字")
    private String password;

    @NotBlank(message = "邮箱不能为空")
    @Email(message = "邮箱格式不正确")
    private String email;

    @NotNull(message = "年龄不能为空")
    @Min(value = 18, message = "年龄必须大于等于18岁")
    @Max(value = 100, message = "年龄必须小于等于100岁")
    private Integer age;

    // getters and setters
}

// 在 Controller 中使用
@RestController
@RequestMapping("/api/users")
public class UserController {

    @PostMapping("/register")
    public ResponseEntity<?> register(
        @RequestBody @Valid UserRegistration registration,
        BindingResult result
    ) {
        if (result.hasErrors()) {
            // 返回验证错误信息
            return ResponseEntity.badRequest().body(result.getAllErrors());
        }

        // 注册逻辑
        userService.register(registration);
        return ResponseEntity.ok().build();
    }
}
```

### 8.4 数据库映射（JPA 示例）

```java
// JPA 注解
@Entity               // 实体类
@Table(name = "users") // 表名
@Id                   // 主键
@GeneratedValue       // 主键生成策略
@Column               // 列
@Transient            // 不映射到数据库
@Lob                  // 大对象（文本或二进制）
@Temporal             // 时间类型
@Enumerated           // 枚举类型
@Embedded             // 嵌入式对象
@OneToOne             // 一对一
@OneToMany            // 一对多
@ManyToOne            // 多对一
@ManyToMany           // 多对多

// 示例：用户实体
@Entity
@Table(name = "t_user")
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "username", nullable = false, unique = true, length = 50)
    private String username;

    @Column(name = "password", nullable = false)
    private String password;

    @Column(name = "email", nullable = false, unique = true)
    private String email;

    @Enumerated(EnumType.STRING)
    @Column(name = "status")
    private UserStatus status;

    @Temporal(TemporalType.TIMESTAMP)
    @Column(name = "created_time")
    private Date createdTime;

    @Lob
    @Column(name = "bio")
    private String bio;

    // 一对多：用户拥有的订单
    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    private List<Order> orders;

    // 多对多：用户的角色
    @ManyToMany(fetch = FetchType.LAZY)
    @JoinTable(
        name = "t_user_role",
        joinColumns = @JoinColumn(name = "user_id"),
        inverseJoinColumns = @JoinColumn(name = "role_id")
    )
    private Set<Role> roles;

    enum UserStatus {
        ACTIVE, INACTIVE, BANNED
    }

    // getters and setters
}
```

### 8.5 事务管理

```java
// 事务注解
@Transactional  // 声明式事务

// 示例：银行转账
@Service
public class TransferService {

    @Autowired
    private AccountDao accountDao;

    @Transactional(
        propagation = Propagation.REQUIRED,  // 事务传播行为
        isolation = Isolation.READ_COMMITTED, // 隔离级别
        timeout = 30,                          // 超时时间（秒）
        readOnly = false,                      // 是否只读
        rollbackFor = Exception.class,         // 回滚异常
        noRollbackFor = BusinessException.class // 不回滚异常
    )
    public void transfer(Long fromId, Long toId, double amount) {
        // 1. 扣款
        accountDao.debit(fromId, amount);

        // 2. 如果发生异常，整个事务回滚
        if (amount <= 0) {
            throw new IllegalArgumentException("金额必须大于0");
        }

        // 3. 加款
        accountDao.credit(toId, amount);
    }

    // 只读事务（查询优化）
    @Transactional(readOnly = true)
    public Account getAccount(Long id) {
        return accountDao.findById(id);
    }
}
```

### 8.6 缓存

```java
// Spring Cache 注解
@Cacheable      // 缓存方法结果
@CachePut       // 更新缓存
@CacheEvict     // 删除缓存
@Caching        // 组合多个缓存操作
@CacheConfig    // 类级别的缓存配置

// 示例：用户服务缓存
@Service
@CacheConfig(cacheNames = "users")
public class UserService {

    @Autowired
    private UserRepository userRepository;

    // 查询时缓存
    @Cacheable(key = "#id")
    public User findById(Long id) {
        System.out.println("从数据库查询用户: " + id);
        return userRepository.findById(id).orElse(null);
    }

    // 更新时更新缓存
    @CachePut(key = "#user.id")
    public User update(User user) {
        return userRepository.save(user);
    }

    // 删除时清除缓存
    @CacheEvict(key = "#id")
    public void deleteById(Long id) {
        userRepository.deleteById(id);
    }

    // 清除所有缓存
    @CacheEvict(allEntries = true)
    public void clearCache() {
    }

    // 组合操作
    @Caching(
        cacheable = @Cacheable(key = "#name"),
        evict = @CacheEvict(key = "#name")
    )
    public User findByName(String name) {
        return userRepository.findByName(name);
    }
}
```

### 8.7 定时任务

```java
// 定时任务注解
@Scheduled      // 定时任务
@EnableScheduling  // 启用定时任务

// 示例：定时任务
@Configuration
@EnableScheduling
public class ScheduledConfig {
}

@Component
public class ScheduledTasks {

    // 固定延迟：上次执行完成后，等待5秒再执行
    @Scheduled(fixedDelay = 5000)
    public void fixedDelayTask() {
        System.out.println("固定延迟任务：" + LocalDateTime.now());
    }

    // 固定频率：每隔5秒执行一次
    @Scheduled(fixedRate = 5000)
    public void fixedRateTask() {
        System.out.println("固定频率任务：" + LocalDateTime.now());
    }

    // Cron 表达式：每天凌晨1点执行
    @Scheduled(cron = "0 0 1 * * ?")
    public void cronTask() {
        System.out.println("Cron任务：" + LocalDateTime.now());
    }

    // 带初始化延迟
    @Scheduled(initialDelay = 1000, fixedRate = 5000)
    public void taskWithInitialDelay() {
        System.out.println("延迟任务：" + LocalDateTime.now());
    }
}
```

### 8.8 单元测试

```java
// JUnit 注解
@Test           // 测试方法
@Before         // 每个测试方法前执行
@After          // 每个测试方法后执行
@BeforeClass    // 所有测试方法前执行一次（静态方法）
@AfterClass     // 所有测试方法后执行一次（静态方法）
@Ignore         // 忽略测试
@Parameterized  // 参数化测试

// 示例：单元测试
public class CalculatorTest {

    private Calculator calculator;

    @Before
    public void setUp() {
        calculator = new Calculator();
    }

    @Test
    public void testAdd() {
        int result = calculator.add(2, 3);
        assertEquals(5, result);
    }

    @Test(expected = ArithmeticException.class)
    public void testDivideByZero() {
        calculator.divide(10, 0);  // 期望抛出异常
    }

    @Test(timeout = 1000)  // 超时时间1秒
    public void testTimeout() {
        calculator.longRunningOperation();
    }

    @Ignore("暂不测试")
    @Test
    public void testIgnored() {
        // 这个测试会被跳过
    }

    @After
    public void tearDown() {
        calculator = null;
    }
}
```

---

## 9. 注解的性能影响和优化建议？

### 答案：

### 9.1 性能影响分析

```java
// 性能测试：注解 vs 非注解

// 测试1：反射读取注解的性能
public class AnnotationPerformanceTest {

    @MyAnnotation(id = 1, value = "test")
    public void annotatedMethod() {
    }

    public void normalMethod() {
    }

    @Test
    public void testAnnotationPerformance() {
        Method annotatedMethod = getMethod("annotatedMethod");
        Method normalMethod = getMethod("normalMethod");

        int iterations = 1000000;

        // 测试1：获取注解
        long start = System.nanoTime();
        for (int i = 0; i < iterations; i++) {
            annotatedMethod.getAnnotation(MyAnnotation.class);
        }
        long duration = System.nanoTime() - start;
        System.out.println("获取注解耗时: " + duration / 1_000_000 + "ms");

        // 测试2：检查注解存在
        start = System.nanoTime();
        for (int i = 0; i < iterations; i++) {
            annotatedMethod.isAnnotationPresent(MyAnnotation.class);
        }
        duration = System.nanoTime() - start;
        System.out.println("检查注解耗时: " + duration / 1_000_000 + "ms");

        // 测试3：调用方法
        start = System.nanoTime();
        for (int i = 0; i < iterations; i++) {
            annotatedMethod.invoke(this);
        }
        duration = System.nanoTime() - start;
        System.out.println("调用注解方法耗时: " + duration / 1_000_000 + "ms");

        start = System.nanoTime();
        for (int i = 0; i < iterations; i++) {
            normalMethod.invoke(this);
        }
        duration = System.nanoTime() - start;
        System.out.println("调用普通方法耗时: " + duration / 1_000_000 + "ms");
    }

    // 测试结果（仅供参考）：
    // 获取注解耗时: 约 200-300ms
    // 检查注解耗时: 约 100-150ms
    // 调用注解方法耗时: 约 50-80ms
    // 调用普通方法耗时: 约 50-80ms
    //
    // 结论：
    // - 反射读取注解有性能开销
    // - 方法调用本身没有额外开销
    // - 频繁的注解操作需要注意性能
}
```

### 9.2 优化建议

#### 建议1：缓存注解信息

```java
// ❌ 不好的做法：每次都读取注解
public class BadCache {

    public void processMethod(Method method) {
        // 每次都读取注解，性能差
        if (method.isAnnotationPresent(MyAnnotation.class)) {
            MyAnnotation annotation = method.getAnnotation(MyAnnotation.class);
            // 处理逻辑
        }
    }
}

// ✅ 好的做法：缓存注解信息
public class GoodCache {

    private final Map<Method, MyAnnotation> annotationCache = new ConcurrentHashMap<>();

    public void processMethod(Method method) {
        // 先从缓存获取
        MyAnnotation annotation = annotationCache.computeIfAbsent(method, m ->
            m.getAnnotation(MyAnnotation.class)
        );

        if (annotation != null) {
            // 处理逻辑
        }
    }
}
```

#### 建议2：使用编译时处理

```java
// ❌ 运行时反射：有性能开销
@RuntimeAnnotation
public class User {
    private String name;
}

// ✅ 编译时生成代码：无运行时开销
@GenerateGetter
public class User {
    private String name;
}

// 编译后自动生成：
public class User {
    private String name;

    public String getName() {
        return name;  // 直接调用，无反射开销
    }
}
```

#### 建议3：选择合适的保留策略

```java
// SOURCE：编译时检查，无运行时开销
@Retention(RetentionPolicy.SOURCE)
public @interface CompileTimeCheck {
}

// CLASS：字节码增强，无反射开销
@Retention(RetentionPolicy.CLASS)
public @interface BytecodeEnhancement {
}

// RUNTIME：运行时处理，有性能开销
@Retention(RetentionPolicy.RUNTIME)
public @interface RuntimeProcessing {
}

// 选择建议：
// 1. 如果只是编译时检查 → SOURCE
// 2. 如果需要字节码增强 → CLASS
// 3. 如果需要运行时读取 → RUNTIME
```

#### 建议4：避免过度使用注解

```java
// ❌ 过度使用：注解泛滥
@Service
@Repository
@Component
@Controller
@RestController
@Transactional
@Cacheable
@Scheduled
@Async
public class UserService {
    // 注解太多，代码可读性差
}

// ✅ 合理使用：必要的注解
@Service
@Transactional
public class UserService {
    // 只使用必要的注解
}
```

### 9.3 性能优化最佳实践

| 优化策略 | 说明 | 示例 |
|---------|------|------|
| **缓存注解** | 避免重复反射读取 | 使用 ConcurrentHashMap 缓存 |
| **编译时处理** | 生成代码代替反射 | Lombok、MapStruct |
| **延迟初始化** | 首次使用时读取 | Spring 的懒加载 |
| **批量处理** | 一次性读取多个注解 | getAnnotations() |
| **选择保留策略** | 根据需求选择 | SOURCE/CLASS/RUNTIME |

---

## 10. 注解的常见陷阱和注意事项？

### 答案：

### 10.1 注解继承的陷阱

```java
// ⚠️ 陷阱：@Inherited 只对类生效，不对方法生效

@Inherited
@Retention(RetentionPolicy.RUNTIME)
@Target({ElementType.TYPE, ElementType.METHOD})
public @interface MyAnnotation {
}

@MyAnnotation  // 父类有注解
public class ParentClass {

    @MyAnnotation  // 父类方法有注解
    public void parentMethod() {
    }
}

public class ChildClass extends ParentClass {

    @Override
    public void parentMethod() {  // 重写父类方法
    }
}

public static void main(String[] args) {
    // ✅ 类注解会被继承
    MyAnnotation classAnnotation =
        ChildClass.class.getAnnotation(MyAnnotation.class);
    System.out.println(classAnnotation != null);  // true

    // ❌ 方法注解不会被继承！
    try {
        Method method = ChildClass.class.getMethod("parentMethod");
        MyAnnotation methodAnnotation =
            method.getAnnotation(MyAnnotation.class);
        System.out.println(methodAnnotation != null);  // false
    } catch (NoSuchMethodException e) {
        e.printStackTrace();
    }
}
```

### 10.2 注解和泛型的组合

```java
// ⚠️ 陷阱：注解不支持泛型

public @interface GenericAnnotation<T> {  // ❌ 编译错误
    T value();
}

// ✅ 正确做法：使用 Class 或 String
public @interface ClassAnnotation {
    Class<?> value();  // 使用 Class
}

public @interface StringAnnotation {
    String value();  // 使用 String
}
```

### 10.3 注解元素的默认值

```java
// ⚠️ 陷阱：基本类型不能使用 null 作为默认值

public @interface BadAnnotation {
    int value() default null;  // ❌ 编译错误
}

// ✅ 正确做法：使用特殊值表示"未设置"
public @interface GoodAnnotation {
    int value() default -1;  // 使用 -1 表示未设置
}

// 或者使用包装类型
public @interface BetterAnnotation {
    Integer value();  // 可以为 null
}
```

### 10.4 注解和数组的默认值

```java
// ⚠️ 陷阱：数组默认值不能是 null

public @interface BadAnnotation {
    String[] values() default null;  // ❌ 编译错误
}

// ✅ 正确做法：使用空数组
public @interface GoodAnnotation {
    String[] values() default {};  // 空数组
}
```

### 10.5 重复注解的陷阱

```java
// ⚠️ 陷阱：Java 8 之前不能重复使用注解

public @interface Schedule {
    String time();
    String day();
}

// Java 8 之前：❌ 编译错误
@Schedule(time = "10:00", day = "Monday")
@Schedule(time = "14:00", day = "Wednesday")  // 重复
public class Meeting {
}

// ✅ Java 8 之前的工作方式：使用数组
public @interface Schedules {
    Schedule[] value();
}

@Schedules({
    @Schedule(time = "10:00", day = "Monday"),
    @Schedule(time = "14:00", day = "Wednesday")
})
public class Meeting {
}

// ✅ Java 8+：使用 @Repeatable
@Repeatable(Schedules.class)
public @interface Schedule {
    String time();
    String day();
}

@Schedule(time = "10:00", day = "Monday")
@Schedule(time = "14:00", day = "Wednesday")  // ✅ 现在可以了
public class Meeting {
}
```

### 10.6 注解代理的陷阱

```java
// ⚠️ 陷阱：注解对象是代理，不能直接使用 == 比较

@MyAnnotation(id = 1, value = "test")
public class Class1 {
}

@MyAnnotation(id = 1, value = "test")
public class Class2 {
}

public static void main(String[] args) {
    MyAnnotation annotation1 = Class1.class.getAnnotation(MyAnnotation.class);
    MyAnnotation annotation2 = Class2.class.getAnnotation(MyAnnotation.class);

    // ❌ 不要使用 == 比较
    System.out.println(annotation1 == annotation2);  // false

    // ✅ 使用 equals 方法
    System.out.println(annotation1.equals(annotation2));  // true
}
```

---

## 总结

### 快速参考表

| 注解 | 作用 | 使用场景 |
|------|------|----------|
| `@Override` | 检查方法重写 | 重写父类或接口方法 |
| `@Deprecated` | 标记过时 | 废弃的 API |
| `@SuppressWarnings` | 抑制警告 | 已知安全的警告 |
| `@Retention` | 定义保留策略 | 定义注解生命周期 |
| `@Target` | 定义使用目标 | 限制注解使用位置 |
| `@Inherited` | 允许继承 | 类级别配置 |
| `@Repeatable` | 允许重复 | Java 8+ 重复注解 |

### 最佳实践

1. **合理使用注解**：不要过度使用，保持代码简洁
2. **选择合适的保留策略**：根据实际需求选择 SOURCE/CLASS/RUNTIME
3. **提供有意义的默认值**：减少使用时的配置负担
4. **文档化注解**：使用 @Documented 生成文档
5. **性能优化**：缓存注解信息，避免频繁反射
6. **避免陷阱**：注意注解继承、泛型、默认值等限制

### 学习路径

```
1. 基础知识
   ├─ 注解的概念和作用
   ├─ 内置注解的使用
   └─ 元注解的理解

2. 自定义注解
   ├─ 定义注解
   ├─ 使用注解
   └─ 理解注解元素

3. 注解处理
   ├─ 编译时处理（APT）
   ├─ 运行时处理（反射）
   └─ 字节码增强

4. 实际应用
   ├─ 框架集成（Spring、MyBatis）
   ├─ 代码生成（Lombok）
   └─ 业务应用（日志、验证）
```

**相关文档**：01-Java基础.md, 03-JVM调试与故障排查.md
