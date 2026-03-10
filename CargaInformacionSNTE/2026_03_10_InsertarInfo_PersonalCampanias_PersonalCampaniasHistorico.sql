-- Procedimiento para insertar un nuevo registro en personalcampanias
CREATE OR REPLACE PROCEDURE catalogos.InsertarPersonalCampania(
    IN p_rfc VARCHAR(20),                -- RFC del personal
    IN p_nombre_campania VARCHAR(200),    -- Nombre de la campaña (descripcion)
    IN p_nombre_estatus VARCHAR(50),       -- Nombre del estatus
    IN p_fecha_estatus TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Fecha del estatus
    IN p_usuario_alta VARCHAR(15) DEFAULT 'SISTEMA' -- Usuario que da de alta
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_idestatusentidad INTEGER;
    v_idpersonalsistedu INTEGER;
    v_idcampania INTEGER;
    v_max_consecutivo INTEGER;
    v_nuevo_consecutivo INTEGER;
    v_datosrequeridos JSON;
    v_campania_descripcion VARCHAR(200);
BEGIN
    -- 1. Validar que el RFC existe en catalogos.personalsisteducativo
    SELECT idpersonalsistedu INTO v_idpersonalsistedu
    FROM catalogos.personalsisteducativo
    WHERE rfc = p_rfc;
    
    IF v_idpersonalsistedu IS NULL THEN
        RAISE EXCEPTION 'El RFC % no existe en el sistema', p_rfc;
    END IF;
    
    -- 2. Buscar la campaña por su descripción en catalogos.campanias
    -- Si no existe, crearla
    SELECT idcampania, descripcion INTO v_idcampania, v_campania_descripcion
    FROM catalogos.campanias
    WHERE LOWER(descripcion) = LOWER(p_nombre_campania);
    
    IF v_idcampania IS NULL THEN
        -- Obtener el máximo idcampania
        SELECT COALESCE(MAX(idcampania), 0) + 1 INTO v_idcampania
        FROM catalogos.campanias;
        
        -- Insertar nueva campaña
        INSERT INTO catalogos.campanias (
            idcampania,
            clave,
            descripcion,
            categoria,
            activo,
            idusuarioalta,
            falta
        ) VALUES (
            v_idcampania,
            UPPER(REGEXP_REPLACE(p_nombre_campania, '[^a-zA-Z0-9]', '_', 'g')),
            p_nombre_campania,
            'GENERAL',
            true,
            p_usuario_alta,
            CURRENT_TIMESTAMP
        );
        
        v_campania_descripcion := p_nombre_campania;
        RAISE NOTICE '✅ Campaña "%" creada con ID: %', p_nombre_campania, v_idcampania;
    END IF;
    
    -- 3. Obtener el ID del estatus basado en el nombre (solo identidad = 3)
    SELECT idestatusentidad INTO v_idestatusentidad
    FROM catalogos.estatusentidades
    WHERE LOWER(nombre) = LOWER(p_nombre_estatus)
    AND identidad = 3;
    
    IF v_idestatusentidad IS NULL THEN
        RAISE EXCEPTION 'El estatus "%" no es válido o no tiene identidad = 3', p_nombre_estatus;
    END IF;
    
    -- 4. Calcular el idconsecutivo máximo y autoincrementarlo
    SELECT COALESCE(MAX(idconsecutivo), 0) INTO v_max_consecutivo
    FROM public.personalcampanias
    WHERE idpersonalsistedu = v_idpersonalsistedu;
    
    v_nuevo_consecutivo := v_max_consecutivo + 1;
    
    -- 5. Crear el JSON con datos requeridos
    v_datosrequeridos := json_build_object();
    
    -- 6. Insertar en personalcampanias
    INSERT INTO public.personalcampanias (
        idpersonalsistedu,
        idconsecutivo,
        idcampania,
        datosrequeridos,
        idestatusentidad,
        idusuarioalta,
        falta,
		idusuariomodificacion,
		fmodificacion
    ) VALUES (
        v_idpersonalsistedu,
        v_nuevo_consecutivo,
        v_idcampania,
        v_datosrequeridos,
        v_idestatusentidad,
        p_usuario_alta,
        p_fecha_estatus,
		p_usuario_alta,
		p_fecha_estatus
    );
    
    -- 7. Insertar en personalcampaniashistorico (idconsecutivo siempre 1)
    INSERT INTO public.personalcampaniashistorico (
        idpersonalsistedu,
        idconsecutivo,
        idsecuencia,
        idestatusentidad,
        observaciones,
        idusuario,
        falta,
        datosanteriores
    ) VALUES (
        v_idpersonalsistedu,
        v_nuevo_consecutivo,
        1,  -- Siempre 1 para el primer registro histórico
        v_idestatusentidad,
        null,
        p_usuario_alta,
        p_fecha_estatus,
        '{}'
    );
    
    -- Mensaje de éxito
    RAISE NOTICE '==========================================';
    RAISE NOTICE '✅ Registro insertado exitosamente:';
    RAISE NOTICE 'RFC: %', p_rfc;
    RAISE NOTICE 'ID Personal: %', v_idpersonalsistedu;
    RAISE NOTICE 'Campaña: % (ID: %)', v_campania_descripcion, v_idcampania;
    RAISE NOTICE 'Estatus: % (ID: %)', p_nombre_estatus, v_idestatusentidad;
    RAISE NOTICE 'Consecutivo: %', v_nuevo_consecutivo;
    RAISE NOTICE '==========================================';
    
EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE '❌ Error al insertar registro: %', SQLERRM;
        RAISE;
END;
$$;