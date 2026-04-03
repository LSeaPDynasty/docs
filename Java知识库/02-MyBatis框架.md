# MyBatis 框架知识

## 目录
1. [MyBatis基础概念](#1-mybatis基础概念)
2. [核心配置](#2-核心配置)
3. [Mapper接口开发](#3-mapper接口开发)
4. [动态SQL](#4-动态sql)
5. [高级特性](#5-高级特性)
6. [MyBatis-Plus拓展](#6-mybatis-plus拓展)

---

## 1. MyBatis基础概念

### 1.1 什么是MyBatis？

**MyBatis** 是一款优秀的**持久层框架**，它支持定制化SQL、存储过程以及高级映射。

### 核心特点：
- **半自动ORM**：需要手写SQL，提供灵活控制
- **SQL与代码分离**：SQL配置在XML文件中
- **动态SQL**：支持根据条件动态生成SQL
- **缓存机制**：一级缓存和二级缓存

### 1.2 MyBatis vs Hibernate

| 特性 | MyBatis | Hibernate |
|------|---------|-----------|
| SQL控制 | 手写SQL，灵活可控 | 自动生成SQL |
| 学习曲线 | 较简单 | 较复杂 |
| 性能优化 | 容易优化 | 难以深入优化 |
| 数据库移植 | 需要修改SQL | 自动适应 |
| 适用场景 | 复杂查询、性能要求高 | 简单CRUD、快速开发 |

### 1.3 基本架构

```
┌─────────────────────────────────────┐
│         应用层 (Application)         │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│      MyBatis API (SqlSession)       │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│   Executor (执行器 - Simple/Reuse)  │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│   MappedStatement (SQL语句 + 参数)  │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│     JDBC (数据库连接 + 执行)         │
└─────────────────────────────────────┘
```

---

## 2. 核心配置

### 2.1 mybatis-config.xml 配置文件

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE configuration PUBLIC "-//mybatis.org//DTD Config 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-config.dtd">
<configuration>
    <!-- 1. 属性配置 -->
    <properties resource="db.properties">
        <property name="username" value="root"/>
    </properties>

    <!-- 2. 全局设置 -->
    <settings>
        <!-- 开启驼峰命名转换 -->
        <setting name="mapUnderscoreToCamelCase" value="true"/>
        <!-- 开启二级缓存 -->
        <setting name="cacheEnabled" value="true"/>
        <!-- 懒加载 -->
        <setting name="lazyLoadingEnabled" value="true"/>
        <!-- 日志实现 -->
        <setting name="logImpl" value="SLF4J"/>
    </settings>

    <!-- 3. 类型别名 -->
    <typeAliases>
        <!-- 单个别名 -->
        <typeAlias type="com.entity.User" alias="User"/>
        <!-- 包扫描（别名就是类名） -->
        <package name="com.entity"/>
    </typeAliases>

    <!-- 4. 类型处理器 -->
    <typeHandlers>
        <typeHandler handler="com.handler.MyTypeHandler"/>
    </typeHandlers>

    <!-- 5. 插件 -->
    <plugins>
        <plugin interceptor="com.github.pagehelper.PageInterceptor"/>
    </plugins>

    <!-- 6. 环境配置 -->
    <environments default="development">
        <environment id="development">
            <!-- 事务管理器：JDBC/MANAGED -->
            <transactionManager type="JDBC"/>
            <!-- 数据源：POOLED/UNPOOLED/JNDI -->
            <dataSource type="POOLED">
                <property name="driver" value="${driver}"/>
                <property name="url" value="${url}"/>
                <property name="username" value="${username}"/>
                <property name="password" value="${password}"/>
            </dataSource>
        </environment>
    </environments>

    <!-- 7. Mapper映射文件 -->
    <mappers>
        <!-- 单个Mapper -->
        <mapper resource="mapper/UserMapper.xml"/>
        <!-- 包扫描 -->
        <package name="com.mapper"/>
    </mappers>
</configuration>
```

### 2.2 Mapper映射文件

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-mapper.dtd">

<!-- namespace: 对应的Mapper接口全限定名 -->
<mapper namespace="com.mapper.UserMapper">

    <!-- 1. 结果映射 -->
    <resultMap id="BaseResultMap" type="User">
        <id column="id" property="id" jdbcType="BIGINT"/>
        <result column="user_name" property="userName" jdbcType="VARCHAR"/>
        <result column="age" property="age" jdbcType="INTEGER"/>
        <result column="email" property="email" jdbcType="VARCHAR"/>
    </resultMap>

    <!-- 2. 字段映射（用于通用查询） -->
    <sql id="Base_Column_List">
        id, user_name, age, email, create_time
    </sql>

    <!-- 3. 增 -->
    <insert id="insert" parameterType="User" useGeneratedKeys="true" keyProperty="id">
        INSERT INTO user (user_name, age, email)
        VALUES (#{userName}, #{age}, #{email})
    </insert>

    <!-- 4. 删 -->
    <delete id="deleteById" parameterType="long">
        DELETE FROM user WHERE id = #{id}
    </delete>

    <!-- 5. 改 -->
    <update id="updateById" parameterType="User">
        UPDATE user
        <set>
            <if test="userName != null">user_name = #{userName},</if>
            <if test="age != null">age = #{age},</if>
            <if test="email != null">email = #{email},</if>
        </set>
        WHERE id = #{id}
    </update>

    <!-- 6. 查 - 单个对象 -->
    <select id="selectById" parameterType="long" resultMap="BaseResultMap">
        SELECT <include refid="Base_Column_List"/>
        FROM user
        WHERE id = #{id}
    </select>

    <!-- 7. 查 - 列表 -->
    <select id="selectAll" resultMap="BaseResultMap">
        SELECT <include refid="Base_Column_List"/>
        FROM user
    </select>

</mapper>
```

### 2.3 常用配置项详解

#### 1. settings 常用配置
```xml
<settings>
    <!-- 驼峰命名转换：user_name -> userName -->
    <setting name="mapUnderscoreToCamelCase" value="true"/>

    <!-- 开启二级缓存 -->
    <setting name="cacheEnabled" value="true"/>

    <!-- 懒加载（关联查询） -->
    <setting name="lazyLoadingEnabled" value="true"/>
    <setting name="aggressiveLazyLoading" value="false"/>

    <!-- 允许多个结果集从单个语句中返回 -->
    <setting name="multipleResultSetsEnabled" value="true"/>

    <!-- 使用列标签代替列名 -->
    <setting name="useColumnLabel" value="true"/>

    <!-- 允许使用方法参数名 -->
    <setting name="useActualParamName" value="true"/>

    <!-- 默认执行器类型：SIMPLE/REUSE/BATCH -->
    <setting name="defaultExecutorType" value="SIMPLE"/>

    <!-- 数据库超时时间（秒） -->
    <setting name="defaultStatementTimeout" value="30"/>

    <!-- 开启自动映射 -->
    <setting name="autoMappingBehavior" value="PARTIAL"/>
</settings>
```

#### 2. typeAlias 别名
```xml
<!-- 方式1：单个配置 -->
<typeAlias type="com.entity.User" alias="User"/>
<typeAlias type="java.util.List" alias="List"/>

<!-- 方式2：包扫描（别名就是类名，不区分大小写） -->
<package name="com.entity"/>

<!-- Java类型内置别名 -->
int -> _int
String -> string
List -> list
Map -> map
```

---

## 3. Mapper接口开发

### 3.1 接口定义规范

```java
// UserMapper.java
public interface UserMapper {

    // 基本CRUD
    int insert(User user);
    int deleteById(Long id);
    int updateById(User user);
    User selectById(Long id);
    List<User> selectAll();

    // 多参数
    List<User> selectByNameAndAge(@Param("name") String name,
                                   @Param("age") Integer age);

    // 集合参数
    List<User> selectByIds(List<Long> ids);

    // 对象参数
    List<User> selectByCondition(UserQuery query);
}
```

### 3.2 参数传递方式

#### 方式1：@Param注解（推荐）
```java
// Mapper接口
List<User> selectByNameAndAge(@Param("name") String name,
                               @Param("age") Integer age);

// XML映射
<select id="selectByNameAndAge" resultMap="BaseResultMap">
    SELECT * FROM user
    WHERE user_name = #{name} AND age = #{age}
</select>
```

#### 方式2：JavaBean
```java
// Mapper接口
List<User> selectByUser(User user);

// XML映射
<select id="selectByUser" resultMap="BaseResultMap">
    SELECT * FROM user
    WHERE user_name = #{userName} AND age = #{age}
</select>
```

#### 方式3：集合参数
```java
// Mapper接口
List<User> selectByIds(List<Long> ids);

// XML映射
<select id="selectByIds" resultMap="BaseResultMap">
    SELECT * FROM user
    WHERE id IN
    <foreach collection="list" item="id" open="(" separator="," close=")">
        #{id}
    </foreach>
</select>
```

#### 方式4：Map参数
```java
// Mapper接口
List<User> selectByMap(Map<String, Object> params);

// XML映射
<select id="selectByMap" resultMap="BaseResultMap">
    SELECT * FROM user
    WHERE user_name = #{name} AND age = #{age}
</select>

// 调用
Map<String, Object> params = new HashMap<>();
params.put("name", "张三");
params.put("age", 25);
userMapper.selectByMap(params);
```

### 3.3 返回结果类型

#### 1. 基本类型
```java
// 返回单个值
Integer count();
String getNameById(Long id);

<select id="count" resultType="java.lang.Integer">
    SELECT COUNT(*) FROM user
</select>
```

#### 2. 对象类型
```java
// 返回单个对象
User selectById(Long id);

<select id="selectById" resultMap="BaseResultMap">
    SELECT * FROM user WHERE id = #{id}
</select>
```

#### 3. 集合类型
```java
// 返回List
List<User> selectAll();

// 返回Map
Map<Long, User> selectMap();

// 返回Map（单列）
@MapKey("id")
Map<Long, User> selectAllToMap();
```

#### 4. ResultMap复杂映射
```xml
<!-- 一对一 -->
<resultMap id="UserWithOrder" type="User">
    <id column="id" property="id"/>
    <result column="user_name" property="userName"/>
    <!-- association: 一对一 -->
    <association property="order" javaType="Order">
        <id column="order_id" property="orderId"/>
        <result column="order_no" property="orderNo"/>
    </association>
</resultMap>

<!-- 一对多 -->
<resultMap id="UserWithOrders" type="User">
    <id column="id" property="id"/>
    <result column="user_name" property="userName"/>
    <!-- collection: 一对多 -->
    <collection property="orders" ofType="Order">
        <id column="order_id" property="orderId"/>
        <result column="order_no" property="orderNo"/>
    </collection>
</resultMap>
```

### 3.4 SqlSession使用

```java
// 1. 获取配置文件
InputStream config = Resources.getResourceAsStream("mybatis-config.xml");

// 2. 创建SqlSessionFactory
SqlSessionFactory sqlSessionFactory = new SqlSessionFactoryBuilder().build(config);

// 3. 获取SqlSession
try (SqlSession session = sqlSessionFactory.openSession()) {
    // 4. 获取Mapper
    UserMapper userMapper = session.getMapper(UserMapper.class);

    // 5. 执行操作
    User user = userMapper.selectById(1L);

    // 6. 提交事务（增删改需要）
    session.commit();
} catch (IOException e) {
    e.printStackTrace();
}

// 手动控制事务
SqlSession session = sqlSessionFactory.openSession(false); // false = 自动提交关闭
try {
    userMapper.insert(user);
    session.commit(); // 手动提交
} catch (Exception e) {
    session.rollback(); // 回滚
} finally {
    session.close();
}
```

---

## 4. 动态SQL

### 4.1 if 标签

```xml
<!-- 根据条件动态拼接SQL -->
<select id="selectByCondition" resultMap="BaseResultMap">
    SELECT * FROM user
    WHERE 1=1
    <if test="userName != null and userName != ''">
        AND user_name = #{userName}
    </if>
    <if test="age != null">
        AND age = #{age}
    </if>
    <if test="email != null and email != ''">
        AND email LIKE CONCAT('%', #{email}, '%')
    </if>
</select>
```

### 4.2 where 标签

```xml
<!-- 自动处理WHERE关键字，避免第一个AND/OR问题 -->
<select id="selectByCondition" resultMap="BaseResultMap">
    SELECT * FROM user
    <where>
        <if test="userName != null">
            AND user_name = #{userName}
        </if>
        <if test="age != null">
            AND age = #{age}
        </if>
        <if test="email != null">
            AND email = #{email}
        </if>
    </where>
</select>

<!-- where标签会自动：
     1. 添加WHERE关键字
     2. 去掉第一个AND/OR
     3. 如果没有条件，不生成WHERE子句
-->
```

### 4.3 set 标签

```xml
<!-- 用于UPDATE语句，自动处理逗号 -->
<update id="updateByCondition">
    UPDATE user
    <set>
        <if test="userName != null">user_name = #{userName},</if>
        <if test="age != null">age = #{age},</if>
        <if test="email != null">email = #{email},</if>
        update_time = NOW()
    </set>
    WHERE id = #{id}
</update>

<!-- set标签会自动：
     1. 添加SET关键字
     2. 去掉最后一个逗号
-->
```

### 4.4 trim 标签

```xml
<!-- 更灵活的前缀/后缀处理 -->
<select id="selectByCondition" resultMap="BaseResultMap">
    SELECT * FROM user
    <trim prefix="WHERE" prefixOverrides="AND |OR ">
        <if test="userName != null">
            AND user_name = #{userName}
        </if>
        <if test="age != null">
            OR age = #{age}
        </if>
    </trim>
</select>

<update id="updateByCondition">
    UPDATE user
    <trim prefix="SET" suffixOverrides=",">
        <if test="userName != null">user_name = #{userName},</if>
        <if test="age != null">age = #{age},</if>
    </trim>
    WHERE id = #{id}
</update>
```

### 4.5 foreach 标签

```xml
<!-- 集合遍历 -->
<select id="selectByIds" resultMap="BaseResultMap">
    SELECT * FROM user
    WHERE id IN
    <foreach collection="list" item="id" open="(" separator="," close=")">
        #{id}
    </foreach>
</select>

<!-- 批量插入 -->
<insert id="batchInsert">
    INSERT INTO user (user_name, age) VALUES
    <foreach collection="list" item="user" separator=",">
        (#{user.userName}, #{user.age})
    </foreach>
</insert>

<!-- 属性说明：
     collection: 要遍历的集合名（list/array/map key）
     item: 遍历元素的变量名
     index: 遍历索引的变量名
     open: 开始字符串
     separator: 分隔符
     close: 结束字符串
-->
```

### 4.6 choose/when/otherwise 标签

```xml
<!-- 类似Java的switch-case -->
<select id="selectByCondition" resultMap="BaseResultMap">
    SELECT * FROM user
    <where>
        <choose>
            <when test="userName != null">
                AND user_name = #{userName}
            </when>
            <when test="email != null">
                AND email = #{email}
            </when>
            <otherwise>
                AND age > 18
            </otherwise>
        </choose>
    </where>
</select>

<!-- 只会执行第一个满足条件的when -->
```

### 4.7 sql/include 标签

```xml
<!-- 定义可重用的SQL片段 -->
<sql id="Base_Column_List">
    id, user_name, age, email, create_time
</sql>

<sql id="Base_Where_Clause">
    <where>
        <if test="userName != null">
            AND user_name = #{userName}
        </if>
        <if test="age != null">
            AND age = #{age}
        </if>
    </where>
</sql>

<!-- 引用SQL片段 -->
<select id="selectAll" resultMap="BaseResultMap">
    SELECT <include refid="Base_Column_List"/>
    FROM user
    <include refid="Base_Where_Clause"/>
</select>

<!-- 可以在include中添加额外内容 -->
<include refid="Base_Column_List">
    <property name="prefix" value="t."/>
</include>
```

---

## 5. 高级特性

### 5.1 缓存机制

#### 一级缓存（SqlSession级别）
```java
// 默认开启，同一个SqlSession中查询相同数据会使用缓存
try (SqlSession session = sqlSessionFactory.openSession()) {
    UserMapper mapper = session.getMapper(UserMapper.class);

    User user1 = mapper.selectById(1L);  // 查询数据库
    User user2 = mapper.selectById(1L);  // 从缓存获取

    System.out.println(user1 == user2);  // true（同一对象）

    // 任何增删改操作会清空一级缓存
    mapper.insert(new User());
    User user3 = mapper.selectById(1L);  // 重新查询数据库
}
```

#### 二级缓存（Mapper级别）
```xml
<!-- 1. 开启二级缓存（mybatis-config.xml） -->
<settings>
    <setting name="cacheEnabled" value="true"/>
</settings>

<!-- 2. 在Mapper.xml中配置缓存 -->
<mapper namespace="com.mapper.UserMapper">
    <!-- 基础缓存配置 -->
    <cache/>

    <!-- 高级配置 -->
    <cache
        eviction="LRU"           <!-- 回收策略：LRU/FIFO/SOFT/WEAK -->
        flushInterval="60000"    <!-- 刷新间隔（毫秒） -->
        size="1024"              <!-- 缓存大小 -->
        readOnly="true"          <!-- 是否只读 -->
    />

    <!-- 单个查询禁用缓存 -->
    <select id="selectById" resultMap="BaseResultMap" useCache="false">
        ...
    </select>
</mapper>
```

```java
// 二级缓存跨SqlSession有效
try (SqlSession session1 = sqlSessionFactory.openSession();
     SqlSession session2 = sqlSessionFactory.openSession()) {

    UserMapper mapper1 = session1.getMapper(UserMapper.class);
    UserMapper mapper2 = session2.getMapper(UserMapper.class);

    User user1 = mapper1.selectById(1L);  // 查询数据库
    session1.commit();  // 必须提交才会写入二级缓存

    User user2 = mapper2.selectById(1L);  // 从二级缓存获取
}
```

### 5.2 关联查询

#### 一对一（association）
```xml
<resultMap id="UserWithOrder" type="User">
    <id column="id" property="id"/>
    <result column="user_name" property="userName"/>

    <!-- 嵌套结果 -->
    <association property="order" javaType="Order">
        <id column="order_id" property="orderId"/>
        <result column="order_no" property="orderNo"/>
    </association>
</resultMap>

<select id="selectUserWithOrder" resultMap="UserWithOrder">
    SELECT
        u.id, u.user_name,
        o.order_id, o.order_no
    FROM user u
    LEFT JOIN orders o ON u.id = o.user_id
    WHERE u.id = #{id}
</select>

<!-- 嵌套查询（分两次查询） -->
<resultMap id="UserWithOrder2" type="User">
    <id column="id" property="id"/>
    <result column="user_name" property="userName"/>
    <association property="order" column="id"
                 select="com.mapper.OrderMapper.selectByUserId"
                 fetchType="lazy"/>
</resultMap>
```

#### 一对多（collection）
```xml
<resultMap id="UserWithOrders" type="User">
    <id column="id" property="id"/>
    <result column="user_name" property="userName"/>

    <!-- 集合映射 -->
    <collection property="orders" ofType="Order">
        <id column="order_id" property="orderId"/>
        <result column="order_no" property="orderNo"/>
    </collection>
</resultMap>

<select id="selectUserWithOrders" resultMap="UserWithOrders">
    SELECT
        u.id, u.user_name,
        o.order_id, o.order_no
    FROM user u
    LEFT JOIN orders o ON u.id = o.user_id
    WHERE u.id = #{id}
</select>
```

### 5.3 分页插件

#### PageHelper使用
```xml
<!-- 1. 添加插件配置 -->
<plugins>
    <plugin interceptor="com.github.pagehelper.PageInterceptor">
        <property name="helperDialect" value="mysql"/>
        <property name="reasonable" value="true"/>
    </plugin>
</plugins>
```

```java
// 2. 使用分页
// 方式1：使用PageHelper
PageHelper.startPage(1, 10);  // 页码, 每页数量
List<User> users = userMapper.selectAll();
PageInfo<User> pageInfo = new PageInfo<>(users);

System.out.println("总记录数：" + pageInfo.getTotal());
System.out.println("总页数：" + pageInfo.getPages());
System.out.println("当前页：" + pageInfo.getPageNum());

// 方式2：使用PageHelper的offset
PageHelper.offsetPage(0, 10);
List<User> users = userMapper.selectAll();

// 方式3：使用Page对象
Page<User> page = PageHelper.startPage(1, 10).doSelectPage(() -> userMapper.selectAll());
```

### 5.4 批量操作

#### 使用ExecutorType.BATCH
```java
// 批量插入
try (SqlSession session = sqlSessionFactory.openSession(ExecutorType.BATCH)) {
    UserMapper mapper = session.getMapper(UserMapper.class);

    for (int i = 0; i < 1000; i++) {
        User user = new User();
        user.setUserName("User" + i);
        mapper.insert(user);  // 不立即执行
    }

    session.commit();  // 批量执行
}
```

#### 使用foreach批量
```xml
<!-- 批量插入 -->
<insert id="batchInsert">
    INSERT INTO user (user_name, age, email)
    VALUES
    <foreach collection="list" item="user" separator=",">
        (#{user.userName}, #{user.age}, #{user.email})
    </foreach>
</insert>

<!-- 批量更新 -->
<update id="batchUpdate">
    <foreach collection="list" item="user" separator=";">
        UPDATE user
        SET user_name = #{user.userName}
        WHERE id = #{user.id}
    </foreach>
</update>
```

### 5.5 插件开发

```java
// 自定义插件
@Intercepts({
    @Signature(
        type = Executor.class,
        method = "update",
        args = {MappedStatement.class, Object.class}
    )
})
public class MyPlugin implements Interceptor {

    @Override
    public Object intercept(Invocation invocation) throws Throwable {
        // 前置处理
        System.out.println("方法执行前");

        // 执行目标方法
        Object result = invocation.proceed();

        // 后置处理
        System.out.println("方法执行后");

        return result;
    }

    @Override
    public Object plugin(Object target) {
        return Plugin.wrap(target, this);
    }

    @Override
    public void setProperties(Properties properties) {
        // 读取配置
    }
}
```

```xml
<!-- 配置插件 -->
<plugins>
    <plugin interceptor="com.plugin.MyPlugin">
        <property name="someProperty" value="value"/>
    </plugin>
</plugins>
```

---

## 6. MyBatis-Plus拓展

> MyBatis-Plus（简称MP）是基于MyBatis的增强工具，提供了通用CRUD接口，简化开发。

### 6.1 核心特性

#### 特性说明：
- **无侵入**：只做增强不做改变，引入它不会对现有工程产生影响
- **损耗小**：启动即会自动注入基本CRUD，性能基本无损耗
- **强大的CRUD操作**：内置通用Mapper、通用Service
- **支持Lambda**：编写查询条件无需担心字段写错
- **支持主键自动生成**：支持多达4种主键策略
- **内置分页插件**：基于MyBatis物理分页

### 6.2 快速开始

#### 1. 添加依赖
```xml
<dependency>
    <groupId>com.baomidou</groupId>
    <artifactId>mybatis-plus-boot-starter</artifactId>
    <version>3.5.3</version>
</dependency>
```

#### 2. 配置文件
```yaml
# application.yml
mybatis-plus:
  # Mapper XML文件位置
  mapper-locations: classpath:mapper/*.xml
  # 实体类包路径
  type-aliases-package: com.entity
  # 配置
  configuration:
    # 驼峰转换
    map-underscore-to-camel-case: true
    # 日志输出
    log-impl: org.apache.ibatis.logging.stdout.StdOutImpl
  # 全局配置
  global-config:
    db-config:
      # 主键类型（AUTO自增，ASSIGN_ID雪花算法）
      id-type: auto
      # 逻辑删除字段
      logic-delete-field: deleted
      logic-delete-value: 1
      logic-not-delete-value: 0
```

#### 3. 实体类
```java
@Data
@TableName("user")  // 表名
public class User {

    @TableId(type = IdType.AUTO)  // 主键自增
    private Long id;

    @TableField("user_name")  // 字段名
    private String userName;

    private Integer age;

    @TableField(select = false)  // 查询时不包含
    private String password;

    @TableLogic  // 逻辑删除
    private Integer deleted;

    @TableField(fill = FieldFill.INSERT)  // 自动填充
    private Date createTime;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private Date updateTime;

    @Version  // 乐观锁
    private Integer version;
}
```

#### 4. Mapper接口
```java
// 只需继承BaseMapper，无需XML
public interface UserMapper extends BaseMapper<User> {
    // 自动拥有CRUD方法
}
```

### 6.3 常用注解

| 注解 | 说明 | 示例 |
|------|------|------|
| `@TableName` | 表名映射 | `@TableName("user")` |
| `@TableId` | 主键标识 | `@TableId(type = IdType.AUTO)` |
| `@TableField` | 字段映射 | `@TableField("user_name")` |
| `@TableLogic` | 逻辑删除 | `@TableLogic` |
| `@Version` | 乐观锁 | `@Version` |
| `@EnumValue` | 枚举映射 | `@EnumValue` |
| `@TableField(exist)` | 是否存在 | `@TableField(exist = false)` |

### 6.4 CRUD操作

#### 1. BaseMapper方法
```java
@Service
public class UserService {

    @Autowired
    private UserMapper userMapper;

    // 1. 插入
    public void insert() {
        User user = new User();
        user.setUserName("张三");
        user.setAge(25);
        userMapper.insert(user);  // 自动返回ID
    }

    // 2. 删除
    public void delete() {
        // 根据ID删除
        userMapper.deleteById(1L);

        // 批量删除
        userMapper.deleteBatchIds(Arrays.asList(1, 2, 3));

        // 条件删除
        userMapper.delete(new QueryWrapper<User>()
            .eq("age", 25));
    }

    // 3. 更新
    public void update() {
        User user = new User();
        user.setId(1L);
        user.setUserName("李四");
        userMapper.updateById(user);

        // 条件更新
        userMapper.update(null, new UpdateWrapper<User>()
            .set("age", 26)
            .eq("user_name", "张三"));
    }

    // 4. 查询
    public void select() {
        // 根据ID查询
        User user = userMapper.selectById(1L);

        // 批量查询
        List<User> users = userMapper.selectBatchIds(Arrays.asList(1, 2, 3));

        // 查询全部
        List<User> all = userMapper.selectList(null);

        // 条件查询
        List<User> list = userMapper.selectList(new QueryWrapper<User>()
            .eq("age", 25)
            .like("user_name", "张"));

        // 查询单个
        User one = userMapper.selectOne(new QueryWrapper<User>()
            .eq("user_name", "张三"));

        // 统计数量
        Long count = userMapper.selectCount(null);
    }
}
```

#### 2. 条件构造器（Wrapper）
```java
// 1. QueryWrapper - 查询条件
QueryWrapper<User> wrapper = new QueryWrapper<>();

// 基本条件
wrapper.eq("user_name", "张三")       // 等于
       .ne("age", 0)                  // 不等于
       .gt("age", 18)                 // 大于
       .lt("age", 60)                 // 小于
       .ge("age", 18)                 // 大于等于
       .le("age", 60)                 // 小于等于
       .between("age", 18, 60)        // BETWEEN
       .like("user_name", "张")        // LIKE
       .notLike("user_name", "李")
       .in("id", Arrays.asList(1, 2, 3))
       .notIn("id", Arrays.asList(4, 5))
       .isNull("email")
       .isNotNull("email");

// 逻辑条件
wrapper.eq("age", 25)
       .or()
       .eq("age", 26);

// 嵌套条件
wrapper.and(w -> w.eq("age", 25)
                    .or()
                    .eq("age", 26));

// 排序
wrapper.orderByAsc("age")
       .orderByDesc("id");

// 2. UpdateWrapper - 更新条件
UpdateWrapper<User> updateWrapper = new UpdateWrapper<>();
updateWrapper.set("age", 26)
             .eq("user_name", "张三");

// 3. LambdaWrapper - 防止字段名写错
LambdaQueryWrapper<User> lambdaWrapper = new LambdaQueryWrapper<>();
lambdaWrapper.eq(User::getUserName, "张三")
             .gt(User::getAge, 18);
```

#### 3. 条件构造器链式调用
```java
// 复杂条件查询
List<User> users = userMapper.selectList(
    new QueryWrapper<User>()
        .eq("age", 25)
        .like("user_name", "张")
        .or(w -> w.eq("age", 26).like("user_name", "李"))
        .orderByDesc("create_time")
);

// 动态条件（避免null值）
QueryWrapper<User> wrapper = new QueryWrapper<>();
wrapper.eq(StringUtils.isNotBlank(userName), "user_name", userName)
       .eq(age != null, "age", age)
       .like(StringUtils.isNotBlank(email), "email", email);
```

### 6.5 Service层接口

#### IService接口
```java
// Service接口
public interface UserService extends IService<User> {
}

// Service实现类
@Service
public class UserServiceImpl extends ServiceImpl<UserMapper, User>
    implements UserService {
}

// 使用
@Autowired
private UserService userService;

// 1. 批量保存
List<User> users = Arrays.asList(user1, user2, user3);
userService.saveBatch(users);

// 2. 保存或更新
userService.saveOrUpdate(user);

// 3. 批量更新
userService.updateBatchById(users);

// 4. 查询单个
User user = userService.getOne(new QueryWrapper<User>()
    .eq("user_name", "张三"));

// 5. 查询列表
List<User> list = userService.list();

// 6. 分页查询
Page<User> page = new Page<>(1, 10);
Page<User> result = userService.page(page,
    new QueryWrapper<User>().eq("age", 25));

// 7. 统计数量
long count = userService.count();
```

### 6.6 分页插件

#### 配置分页插件
```java
@Configuration
public class MyBatisPlusConfig {

    @Bean
    public MybatisPlusInterceptor mybatisPlusInterceptor() {
        MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();

        // 分页插件
        interceptor.addInnerInterceptor(new PaginationInnerInterceptor(DbType.MYSQL));

        // 乐观锁插件
        interceptor.addInnerInterceptor(new OptimisticLockerInnerInterceptor());

        // 阻断插件（防止全表更新删除）
        interceptor.addInnerInterceptor(new BlockAttackInnerInterceptor());

        return interceptor;
    }
}
```

#### 使用分页
```java
// 1. 基础分页
Page<User> page = new Page<>(1, 10);  // 当前页, 每页数量
Page<User> result = userMapper.selectPage(page, null);
System.out.println("总记录数：" + result.getTotal());
System.out.println("总页数：" + result.getPages());
System.out.println("当前页数据：" + result.getRecords());

// 2. 条件分页
Page<User> page = new Page<>(1, 10);
LambdaQueryWrapper<User> wrapper = new LambdaQueryWrapper<>();
wrapper.eq(User::getAge, 25);
Page<User> result = userMapper.selectPage(page, wrapper);

// 3. 不查询总数
Page<User> page = new Page<>(1, 10, false);  // false = 不查总数
Page<User> result = userMapper.selectPage(page, null);
```

### 6.7 代码生成器

```java
public class CodeGenerator {

    public static void main(String[] args) {
        // 1. 数据源配置
        DataSourceConfig dataSourceConfig = new DataSourceConfig.Builder(
            "jdbc:mysql://localhost:3306/mydb",
            "root",
            "password"
        ).build();

        // 2. 代码生成器配置
        AutoGenerator generator = new AutoGenerator(dataSourceConfig);

        // 3. 全局配置
        GlobalConfig globalConfig = new GlobalConfig.Builder()
            .outputDir(System.getProperty("user.dir") + "/src/main/java")
            .author("YourName")
            .enableSwagger()  // 开启swagger
            .dateType(DateType.TIME_PACK)  // 时间类型
            .commentDate("yyyy-MM-dd")
            .build();

        // 4. 包配置
        PackageConfig packageConfig = new PackageConfig.Builder()
            .parent("com.example")
            .moduleName("system")
            .entity("entity")
            .mapper("mapper")
            .service("service")
            .controller("controller")
            .build();

        // 5. 策略配置
        StrategyConfig strategyConfig = new StrategyConfig.Builder()
            .addInclude("user", "role")  // 表名
            .addTablePrefix("t_")  // 表前缀过滤
            .entityBuilder()
                .enableLombok()  // 启用Lombok
                .enableTableFieldAnnotation()  // 启用字段注解
                .logicDeleteColumnName("deleted")  // 逻辑删除
                .versionColumnName("version")  // 乐观锁
            .mapperBuilder()
                .enableMapperAnnotation()  // 启用Mapper注解
            .serviceBuilder()
                .formatServiceFileName("I%sService")  // 接口命名
                .formatServiceImplFileName("%sServiceImpl")
            .controllerBuilder()
                .enableRestStyle()  // REST风格
            .build();

        // 6. 执行生成
        generator.global(globalConfig)
                .packageInfo(packageConfig)
                .strategy(strategyConfig)
                .execute();
    }
}
```

### 6.8 MyBatis-Plus最佳实践

#### 1. 避免全表更新
```java
// ❌ 危险：会更新所有记录
userMapper.update(null, new UpdateWrapper<>());

// ✅ 安全：添加WHERE条件
userMapper.update(null, new UpdateWrapper<>().eq("id", 1));

// 配置阻断插件
@Bean
public MybatisPlusInterceptor mybatisPlusInterceptor() {
    MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();
    interceptor.addInnerInterceptor(new BlockAttackInnerInterceptor());
    return interceptor;
}
```

#### 2. 逻辑删除
```java
// 实体类
@TableLogic
private Integer deleted;

// 配置
mybatis-plus:
  global-config:
    db-config:
      logic-delete-field: deleted
      logic-delete-value: 1
      logic-not-delete-value: 0

// 自动过滤已删除数据
userMapper.selectList(null);  // 自动添加 WHERE deleted = 0
```

#### 3. 自动填充
```java
// 1. 实现MetaObjectHandler
@Component
public class MyMetaObjectHandler implements MetaObjectHandler {

    @Override
    public void insertFill(MetaObject metaObject) {
        this.strictInsertFill(metaObject, "createTime", Date.class, new Date());
        this.strictInsertFill(metaObject, "updateTime", Date.class, new Date());
    }

    @Override
    public void updateFill(MetaObject metaObject) {
        this.strictUpdateFill(metaObject, "updateTime", Date.class, new Date());
    }
}

// 2. 实体类字段添加注解
@TableField(fill = FieldFill.INSERT)
private Date createTime;

@TableField(fill = FieldFill.INSERT_UPDATE)
private Date updateTime;
```

#### 4. 多租户
```java
// 1. 配置多租户插件
@Bean
public MybatisPlusInterceptor mybatisPlusInterceptor() {
    MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();

    // 多租户插件
    interceptor.addInnerInterceptor(new TenantLineInnerInterceptor(
        new TenantLineHandler() {
            @Override
            public Expression getTenantId() {
                return new LongValue(getCurrentTenantId());
            }

            @Override
            public boolean ignoreTable(String tableName) {
                return "system_config".equals(tableName);  // 忽略表
            }
        }
    ));

    return interceptor;
}

// 2. 实体类添加租户字段
@TableField(fill = FieldFill.INSERT)
private Long tenantId;
```

---

## 总结

### MyBatis核心要点：
1. **配置文件**：mybatis-config.xml + Mapper.xml
2. **Mapper接口**：接口与XML映射关系
3. **动态SQL**：if、where、foreach等标签
4. **缓存机制**：一级缓存（SqlSession）+ 二级缓存（Mapper）
5. **关联查询**：association（一对一）+ collection（一对多）

### MyBatis-Plus核心要点：
1. **BaseMapper**：通用CRUD接口
2. **条件构造器**：Wrapper链式查询
3. **IService**：通用Service层
4. **代码生成器**：快速生成代码
5. **插件体系**：分页、乐观锁、多租户等

### 选择建议：
- **MyBatis**：复杂SQL、性能要求高、需要精细控制
- **MyBatis-Plus**：快速开发、简单CRUD为主、减少重复代码
