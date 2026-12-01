---
tipo: guia
tema: hadoop
idioma: es
responsable: rquispe
estado: vigente
proxima_revision: 2027-01-22
reemplazado_por:
---

# Despliegue del clúster Hadoop y Spark

Procedimiento para levantar el clúster `bd-prod` desde cero o para agregar un nodo de datos.

## Requisitos previos

- Servidores con Rocky Linux 9, 128 GB de RAM y 12 discos de 4 TB en los nodos de datos.
- Usuario `hadoop` creado en todos los nodos, con acceso SSH sin contraseña desde `bd-edge01`.
- Java 11 (OpenJDK) instalado.
- Resolución de nombres configurada: cada nodo debe resolver a todos los demás por nombre corto.

## Pasos

1. Descargar Hadoop 3.3.6 y Spark 3.5.1 en `bd-edge01` y copiarlos a `/opt` de cada nodo.
2. Copiar la configuración del repositorio `bd-config` a `/opt/hadoop/etc/hadoop/`.
3. Formatear el NameNode activo, solo la primera vez:

   ```bash
   sudo -u hadoop hdfs namenode -format bd-prod
   ```

4. Iniciar los JournalNodes y luego los NameNodes `bd-nn01` y `bd-nn02`.
5. Iniciar los DataNodes y el ResourceManager:

   ```bash
   sudo -u hadoop start-dfs.sh
   sudo -u hadoop start-yarn.sh
   ```

6. Verificar que los 6 DataNodes aparecen vivos:

   ```bash
   hdfs dfsadmin -report | grep "Live datanodes"
   ```

## Agregar un nodo de datos

1. Preparar el servidor con los requisitos previos.
2. Agregar su nombre al archivo `workers` en `bd-edge01` y copiar la configuración.
3. Iniciar el DataNode y el NodeManager en el nodo nuevo.
4. Ejecutar el balanceador fuera del horario de procesamiento: `hdfs balancer -threshold 10`.

## Puertos

| Servicio | Puerto |
|---|---|
| NameNode, interfaz web | 9870 |
| NameNode, RPC | 8020 |
| ResourceManager, interfaz web | 8088 |
| Spark History Server | 18080 |
| HiveServer2 | 10000 |

## Errores frecuentes

- Un DataNode no aparece: revisar que el `clusterID` de su disco coincida con el del NameNode.
- El NameNode queda en modo seguro: esperar a que reporten los bloques o salir con `hdfs dfsadmin -safemode leave` solo si se sabe por qué.
