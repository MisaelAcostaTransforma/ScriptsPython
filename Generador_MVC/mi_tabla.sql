
CREATE TABLE catalogos.epicas (
    idepica int4 NOT NULL,
    idproyecto int4 NOT NULL,
    descripcion varchar(50) NULL,
    idusuarioalta varchar(15) NULL,
    idusuariomodificacion varchar(15) NULL,
    falta timestamp(0) NOT NULL,
    fmodificacion timestamp(0) NOT NULL,
    activo bool DEFAULT true NULL,
    idestado int4 NULL,
    idcliente int4 NULL,
    CONSTRAINT epicas_pkey PRIMARY KEY (idepica)
);
