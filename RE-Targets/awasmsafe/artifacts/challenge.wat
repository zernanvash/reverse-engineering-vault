(module
  (type (;0;) (func (param i32) (result i32)))
  (type (;1;) (func))
  (type (;2;) (func (param i32 i32 i32 i32 i32)))
  (type (;3;) (func (result i32)))
  (type (;4;) (func (param i32 i32 i32) (result i32)))
  (type (;5;) (func (param i32 i32)))
  (type (;6;) (func (param i32 i32) (result i32)))
  (type (;7;) (func (param i32)))
  (import "env" "memory" (memory (;0;) 2))
  (import "env" "e" (func (;0;) (type 0)))
  (func (;1;) (type 1)
    i32.const 67584
    i32.const 0
    i32.const 1016
    memory.fill
    call 5)
  (func (;2;) (type 2) (param i32 i32 i32 i32 i32)
    (local i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32)
    global.get 0
    i32.const 48
    i32.sub
    local.set 5
    local.get 5
    local.get 0
    i32.store offset=44
    local.get 5
    local.get 1
    i32.store offset=40
    local.get 5
    local.get 2
    i32.store offset=36
    local.get 5
    local.get 3
    i32.store offset=32
    local.get 5
    local.get 4
    i32.store offset=28
    local.get 5
    i32.const 0
    i32.store offset=24
    local.get 5
    i32.const 0
    i32.store offset=20
    local.get 5
    i32.const 0
    i32.store offset=16
    local.get 5
    i32.const 0
    i32.store offset=12
    block  ;; label = @1
      loop  ;; label = @2
        local.get 5
        i32.load offset=12
        i32.const 256
        i32.lt_s
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 5
        i32.load offset=12
        local.set 6
        local.get 5
        i32.load offset=12
        local.get 6
        i32.store8 offset=67584
        local.get 5
        i32.load offset=36
        local.get 5
        i32.load offset=12
        local.get 5
        i32.load offset=32
        i32.rem_s
        i32.add
        i32.load8_u
        local.set 7
        local.get 5
        i32.load offset=12
        local.get 7
        i32.store8 offset=67840
        local.get 5
        local.get 5
        i32.load offset=12
        i32.const 1
        i32.add
        i32.store offset=12
        br 0 (;@2;)
      end
    end
    local.get 5
    i32.const 0
    i32.store offset=8
    block  ;; label = @1
      loop  ;; label = @2
        local.get 5
        i32.load offset=8
        i32.const 256
        i32.lt_s
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 5
        i32.load offset=24
        local.set 8
        local.get 5
        i32.load offset=8
        local.set 9
        i32.const 255
        drop
        local.get 8
        local.get 9
        i32.load8_u offset=67584
        i32.add
        local.set 10
        local.get 5
        i32.load offset=8
        local.set 11
        i32.const 255
        drop
        local.get 5
        local.get 10
        local.get 11
        i32.load8_u offset=67840
        i32.add
        i32.const 256
        i32.rem_s
        i32.store offset=24
        local.get 5
        i32.load offset=24
        i32.load8_u offset=67584
        local.set 12
        i32.const 0
        local.get 12
        i32.store8 offset=68096
        local.get 5
        i32.load offset=8
        i32.load8_u offset=67584
        local.set 13
        local.get 5
        i32.load offset=24
        local.get 13
        i32.store8 offset=67584
        i32.const 0
        i32.load8_u offset=68096
        local.set 14
        local.get 5
        i32.load offset=8
        local.get 14
        i32.store8 offset=67584
        local.get 5
        local.get 5
        i32.load offset=8
        i32.const 1
        i32.add
        i32.store offset=8
        br 0 (;@2;)
      end
    end
    local.get 5
    i32.const 0
    i32.store offset=24
    local.get 5
    i32.const 0
    i32.store offset=4
    block  ;; label = @1
      loop  ;; label = @2
        local.get 5
        i32.load offset=4
        local.get 5
        i32.load offset=40
        i32.lt_s
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 5
        local.get 5
        i32.load offset=16
        i32.const 1
        i32.add
        i32.const 256
        i32.rem_s
        i32.store offset=16
        local.get 5
        i32.load offset=24
        local.set 15
        local.get 5
        i32.load offset=16
        local.set 16
        i32.const 255
        drop
        local.get 5
        local.get 15
        local.get 16
        i32.load8_u offset=67584
        i32.add
        i32.const 256
        i32.rem_s
        i32.store offset=24
        local.get 5
        i32.load offset=24
        i32.load8_u offset=67584
        local.set 17
        i32.const 0
        local.get 17
        i32.store8 offset=68096
        local.get 5
        i32.load offset=16
        i32.load8_u offset=67584
        local.set 18
        local.get 5
        i32.load offset=24
        local.get 18
        i32.store8 offset=67584
        i32.const 0
        i32.load8_u offset=68096
        local.set 19
        local.get 5
        i32.load offset=16
        local.get 19
        i32.store8 offset=67584
        local.get 5
        i32.load offset=16
        local.set 20
        i32.const 255
        drop
        local.get 20
        i32.load8_u offset=67584
        local.set 21
        local.get 5
        i32.load offset=24
        local.set 22
        i32.const 255
        drop
        local.get 5
        local.get 21
        local.get 22
        i32.load8_u offset=67584
        i32.add
        i32.const 256
        i32.rem_s
        i32.store offset=20
        local.get 5
        i32.load offset=44
        local.get 5
        i32.load offset=4
        i32.add
        i32.load8_s
        local.set 23
        local.get 5
        i32.load offset=20
        local.set 24
        i32.const 255
        drop
        local.get 23
        local.get 24
        i32.load8_u offset=67584
        i32.xor
        local.set 25
        local.get 5
        i32.load offset=28
        local.get 5
        i32.load offset=4
        i32.add
        local.get 25
        i32.store8
        local.get 5
        local.get 5
        i32.load offset=4
        i32.const 1
        i32.add
        i32.store offset=4
        br 0 (;@2;)
      end
    end
    return)
  (func (;3;) (type 3) (result i32)
    (local i32 i32 i32)
    i32.const 0
    i32.load offset=67580
    i32.const 268455851
    i32.mul
    local.set 0
    i32.const 0
    local.get 0
    i32.store offset=67580
    i32.const 0
    i32.load offset=67580
    i32.const 1083430591
    i32.add
    local.set 1
    i32.const 0
    local.get 1
    i32.store offset=67580
    i32.const 0
    i32.load offset=67580
    i32.const 1
    i32.shr_u
    local.set 2
    i32.const 0
    local.get 2
    i32.store offset=67580
    i32.const 0
    i32.load offset=67580
    i32.const 255
    i32.and
    i32.extend8_s
    return)
  (func (;4;) (type 4) (param i32 i32 i32) (result i32)
    (local i32 i32 i32 i32 i32 i32 i32 i32)
    global.get 0
    i32.const 16
    i32.sub
    local.set 3
    local.get 3
    local.get 0
    i32.store8 offset=14
    local.get 3
    local.get 1
    i32.store8 offset=13
    local.get 3
    local.get 2
    i32.store8 offset=12
    local.get 3
    i32.load8_u offset=14
    local.set 4
    i32.const 3
    local.set 5
    local.get 4
    local.get 5
    i32.and
    local.set 6
    local.get 6
    local.get 5
    i32.gt_u
    drop
    block  ;; label = @1
      block  ;; label = @2
        block  ;; label = @3
          block  ;; label = @4
            block  ;; label = @5
              block  ;; label = @6
                local.get 6
                br_table 0 (;@6;) 1 (;@5;) 2 (;@4;) 3 (;@3;) 4 (;@2;)
              end
              i32.const 255
              drop
              local.get 3
              i32.load8_u offset=13
              local.set 7
              i32.const 255
              drop
              local.get 3
              local.get 7
              local.get 3
              i32.load8_u offset=12
              i32.add
              i32.const 255
              i32.and
              i32.store8 offset=15
              br 4 (;@1;)
            end
            i32.const 255
            drop
            local.get 3
            i32.load8_u offset=13
            local.set 8
            i32.const 255
            drop
            local.get 3
            local.get 8
            local.get 3
            i32.load8_u offset=12
            i32.sub
            i32.const 255
            i32.and
            i32.store8 offset=15
            br 3 (;@1;)
          end
          i32.const 255
          drop
          local.get 3
          i32.load8_u offset=13
          local.set 9
          i32.const 255
          drop
          local.get 3
          local.get 9
          local.get 3
          i32.load8_u offset=12
          i32.xor
          i32.const 255
          i32.and
          i32.store8 offset=15
          br 2 (;@1;)
        end
        i32.const 255
        drop
        local.get 3
        i32.load8_u offset=13
        i32.const 2
        i32.shl
        local.set 10
        i32.const 255
        drop
        local.get 3
        local.get 10
        local.get 3
        i32.load8_u offset=12
        i32.add
        i32.const 255
        i32.and
        i32.store8 offset=15
        br 1 (;@1;)
      end
      local.get 3
      i32.const 255
      i32.store8 offset=15
    end
    i32.const 255
    drop
    local.get 3
    i32.load8_u offset=15
    return)
  (func (;5;) (type 1)
    (local i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32)
    global.get 0
    i32.const 160
    i32.sub
    local.set 0
    local.get 0
    global.set 0
    call 6
    local.get 0
    i32.const 0
    i32.store offset=156
    block  ;; label = @1
      loop  ;; label = @2
        local.get 0
        i32.load offset=156
        i32.const 16
        i32.lt_u
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        call 3
        local.set 1
        local.get 0
        i32.load offset=156
        i32.load8_u offset=67280
        local.set 2
        call 3
        local.set 3
        local.get 1
        i32.const 255
        i32.and
        local.get 2
        i32.const 255
        i32.and
        local.get 3
        i32.const 255
        i32.and
        call 4
        local.set 4
        local.get 0
        i32.load offset=156
        local.get 4
        i32.store8 offset=67280
        local.get 0
        local.get 0
        i32.load offset=156
        i32.const 1
        i32.add
        i32.store offset=156
        br 0 (;@2;)
      end
    end
    i32.const 67296
    i32.const 9
    call 7
    call 8
    local.get 0
    i32.const 0
    i32.store offset=152
    block  ;; label = @1
      loop  ;; label = @2
        local.get 0
        i32.load offset=152
        i32.const 0
        i32.load offset=65640
        i32.lt_u
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 0
        i32.load offset=152
        local.set 5
        i32.const 65872
        local.get 5
        i32.const 26
        i32.mul
        i32.add
        local.set 6
        local.get 0
        i32.load offset=152
        local.set 7
        local.get 6
        i32.const 65648
        local.get 7
        i32.const 2
        i32.shl
        i32.add
        i32.load
        call 7
        local.get 0
        local.get 0
        i32.load offset=152
        i32.const 1
        i32.add
        i32.store offset=152
        br 0 (;@2;)
      end
    end
    i32.const 65600
    i32.const 39
    call 7
    i32.const 65600
    call 0
    drop
    i32.const 67504
    i32.const 23
    call 7
    local.get 0
    i32.const 0
    i32.store offset=12
    block  ;; label = @1
      loop  ;; label = @2
        local.get 0
        i32.load offset=12
        i32.const 0
        i32.load offset=65640
        i32.lt_u
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 0
        i32.const 16
        i32.add
        local.set 8
        local.get 0
        i32.load offset=12
        local.set 9
        i32.const 65872
        local.get 9
        i32.const 26
        i32.mul
        i32.add
        local.set 10
        local.get 0
        i32.load offset=12
        local.set 11
        i32.const 65648
        local.get 11
        i32.const 2
        i32.shl
        i32.add
        i32.load
        local.set 12
        block  ;; label = @3
          local.get 12
          i32.eqz
          br_if 0 (;@3;)
          local.get 8
          local.get 10
          local.get 12
          memory.copy
        end
        local.get 0
        i32.const 16
        i32.add
        i32.const 65545
        call 11
        drop
        local.get 0
        i32.load offset=12
        i32.const 8
        i32.add
        i32.const 1
        i32.sub
        i32.const 8
        i32.rem_s
        i32.load8_s offset=67572
        local.get 0
        i32.const 16
        i32.add
        call 0
        i32.add
        i32.const 255
        i32.and
        local.set 13
        local.get 0
        i32.load offset=12
        i32.const 7
        i32.and
        local.set 14
        local.get 14
        local.get 13
        local.get 14
        i32.load8_s offset=67572
        i32.xor
        i32.store8 offset=67572
        local.get 0
        local.get 0
        i32.load offset=12
        i32.const 1
        i32.add
        i32.store offset=12
        br 0 (;@2;)
      end
    end
    local.get 0
    i32.const 0
    i32.store offset=8
    block  ;; label = @1
      loop  ;; label = @2
        local.get 0
        i32.load offset=8
        i32.const 36
        i32.lt_u
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 0
        i32.load offset=8
        i32.const 7
        i32.and
        i32.load8_s offset=67572
        local.set 15
        local.get 0
        i32.load offset=8
        local.set 16
        local.get 16
        local.get 15
        local.get 16
        i32.load8_s offset=67536
        i32.xor
        i32.store8 offset=67536
        local.get 0
        local.get 0
        i32.load offset=8
        i32.const 1
        i32.add
        i32.store offset=8
        br 0 (;@2;)
      end
    end
    local.get 0
    i32.const 160
    i32.add
    global.set 0
    return)
  (func (;6;) (type 1)
    (local i32)
    global.get 0
    i32.const 16
    i32.sub
    local.set 0
    local.get 0
    global.set 0
    local.get 0
    i32.const 0
    i32.store offset=12
    block  ;; label = @1
      loop  ;; label = @2
        local.get 0
        i32.load offset=12
        i32.const 3000
        i32.lt_s
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        i32.const 65536
        call 0
        drop
        local.get 0
        local.get 0
        i32.load offset=12
        i32.const 1
        i32.add
        i32.store offset=12
        br 0 (;@2;)
      end
    end
    local.get 0
    i32.const 16
    i32.add
    global.set 0
    return)
  (func (;7;) (type 5) (param i32 i32)
    (local i32 i32 i32)
    global.get 0
    i32.const 16
    i32.sub
    local.set 2
    local.get 2
    local.get 0
    i32.store offset=12
    local.get 2
    local.get 1
    i32.store offset=8
    local.get 2
    i32.const 0
    i32.store offset=4
    block  ;; label = @1
      loop  ;; label = @2
        local.get 2
        i32.load offset=4
        local.get 2
        i32.load offset=8
        i32.lt_u
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 2
        i32.load offset=4
        i32.const 15
        i32.and
        i32.load8_s offset=67280
        local.set 3
        local.get 2
        i32.load offset=12
        local.get 2
        i32.load offset=4
        i32.add
        local.set 4
        local.get 4
        local.get 3
        local.get 4
        i32.load8_s
        i32.xor
        i32.store8
        local.get 2
        local.get 2
        i32.load offset=4
        i32.const 1
        i32.add
        i32.store offset=4
        br 0 (;@2;)
      end
    end
    return)
  (func (;8;) (type 1)
    (local i32)
    global.get 0
    i32.const 16
    i32.sub
    local.set 0
    local.get 0
    global.set 0
    local.get 0
    i32.const 0
    i32.store offset=12
    block  ;; label = @1
      loop  ;; label = @2
        local.get 0
        i32.load offset=12
        i32.const 3000
        i32.lt_s
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        i32.const 67296
        call 0
        drop
        local.get 0
        local.get 0
        i32.load offset=12
        i32.const 1
        i32.add
        i32.store offset=12
        br 0 (;@2;)
      end
    end
    local.get 0
    i32.const 16
    i32.add
    global.set 0
    return)
  (func (;9;) (type 0) (param i32) (result i32)
    (local i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32)
    global.get 0
    i32.const 320
    i32.sub
    local.set 1
    local.get 1
    global.set 0
    local.get 1
    local.get 0
    i32.store offset=312
    call 8
    i32.const 67504
    call 0
    local.set 2
    i32.const 0
    local.get 2
    i32.store offset=67580
    local.get 1
    i32.const 36
    i32.store offset=308
    local.get 1
    local.get 1
    i32.load offset=308
    call 17
    i32.store offset=304
    local.get 1
    i32.load offset=304
    local.set 3
    local.get 1
    i32.load offset=308
    local.set 4
    i32.const 67536
    local.set 5
    block  ;; label = @1
      local.get 4
      i32.eqz
      br_if 0 (;@1;)
      local.get 3
      local.get 5
      local.get 4
      memory.copy
    end
    local.get 1
    i32.const 0
    i32.store offset=300
    block  ;; label = @1
      loop  ;; label = @2
        local.get 1
        i32.load offset=300
        local.get 1
        i32.load offset=308
        i32.lt_u
        i32.const 1
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        call 3
        i32.extend8_s
        local.set 6
        local.get 1
        i32.load offset=304
        local.get 1
        i32.load offset=300
        i32.add
        local.set 7
        local.get 7
        local.get 6
        local.get 7
        i32.load8_s
        i32.xor
        i32.store8
        local.get 1
        local.get 1
        i32.load offset=300
        i32.const 1
        i32.add
        i32.store offset=300
        br 0 (;@2;)
      end
    end
    call 8
    local.get 1
    i32.const 187
    i32.store offset=296
    local.get 1
    local.get 1
    i32.load offset=296
    call 17
    i32.store offset=292
    local.get 1
    i32.load offset=292
    local.set 8
    local.get 1
    i32.load offset=296
    local.set 9
    i32.const 67312
    local.set 10
    block  ;; label = @1
      local.get 9
      i32.eqz
      br_if 0 (;@1;)
      local.get 8
      local.get 10
      local.get 9
      memory.copy
    end
    local.get 1
    i32.load offset=292
    local.get 1
    i32.load offset=296
    call 7
    local.get 1
    local.get 1
    i32.load offset=292
    call 0
    i32.store offset=288
    local.get 1
    i32.load offset=292
    local.set 11
    local.get 1
    i32.load offset=296
    local.set 12
    i32.const 0
    local.set 13
    block  ;; label = @1
      local.get 12
      i32.eqz
      br_if 0 (;@1;)
      local.get 11
      local.get 13
      local.get 12
      memory.fill
    end
    local.get 1
    i32.load offset=292
    call 20
    call 8
    local.get 1
    local.get 1
    i32.load offset=312
    call 14
    i32.store offset=284
    block  ;; label = @1
      block  ;; label = @2
        local.get 1
        i32.load offset=284
        local.get 1
        i32.load offset=308
        i32.ne
        i32.const 1
        i32.and
        i32.eqz
        br_if 0 (;@2;)
        local.get 1
        i32.load offset=304
        call 20
        local.get 1
        i32.load offset=288
        call 20
        local.get 1
        i32.const 0
        i32.store offset=316
        br 1 (;@1;)
      end
      local.get 1
      i32.const 16
      i32.add
      local.set 14
      i32.const 256
      local.set 15
      local.get 14
      i32.const 0
      local.get 15
      memory.fill
      local.get 1
      i32.load offset=312
      local.set 16
      local.get 1
      i32.load offset=284
      local.set 17
      local.get 1
      i32.load offset=288
      local.set 18
      local.get 1
      i32.const 16
      i32.add
      local.set 19
      local.get 16
      local.get 17
      local.get 18
      i32.const 32
      local.get 19
      call 2
      local.get 1
      i32.load offset=288
      call 20
      call 8
      local.get 1
      i32.load offset=312
      call 20
      local.get 1
      local.get 1
      i32.const 16
      i32.add
      local.get 1
      i32.load offset=304
      local.get 1
      i32.load offset=308
      call 10
      i32.const 0
      i32.eq
      i32.const 1
      i32.and
      i32.store offset=12
      local.get 1
      i32.load offset=304
      call 20
      local.get 1
      local.get 1
      i32.load offset=12
      i32.store offset=316
    end
    local.get 1
    i32.load offset=316
    local.set 20
    local.get 1
    i32.const 320
    i32.add
    global.set 0
    local.get 20
    return)
  (func (;10;) (type 4) (param i32 i32 i32) (result i32)
    (local i32 i32 i32)
    i32.const 0
    local.set 3
    block  ;; label = @1
      local.get 2
      i32.eqz
      br_if 0 (;@1;)
      block  ;; label = @2
        loop  ;; label = @3
          local.get 0
          i32.load8_u
          local.tee 4
          local.get 1
          i32.load8_u
          local.tee 5
          i32.ne
          br_if 1 (;@2;)
          local.get 1
          i32.const 1
          i32.add
          local.set 1
          local.get 0
          i32.const 1
          i32.add
          local.set 0
          local.get 2
          i32.const -1
          i32.add
          local.tee 2
          br_if 0 (;@3;)
          br 2 (;@1;)
        end
      end
      local.get 4
      local.get 5
      i32.sub
      local.set 3
    end
    local.get 3)
  (func (;11;) (type 6) (param i32 i32) (result i32)
    local.get 0
    local.get 0
    call 14
    i32.add
    local.get 1
    call 13
    drop
    local.get 0)
  (func (;12;) (type 6) (param i32 i32) (result i32)
    (local i32 i32)
    block  ;; label = @1
      block  ;; label = @2
        block  ;; label = @3
          local.get 1
          local.get 0
          i32.xor
          i32.const 3
          i32.and
          i32.eqz
          br_if 0 (;@3;)
          local.get 1
          i32.load8_u
          local.set 2
          br 1 (;@2;)
        end
        block  ;; label = @3
          local.get 1
          i32.const 3
          i32.and
          i32.eqz
          br_if 0 (;@3;)
          local.get 0
          local.get 1
          i32.load8_u
          local.tee 2
          i32.store8
          block  ;; label = @4
            local.get 2
            br_if 0 (;@4;)
            local.get 0
            return
          end
          local.get 0
          i32.const 1
          i32.add
          local.set 3
          block  ;; label = @4
            local.get 1
            i32.const 1
            i32.add
            local.tee 2
            i32.const 3
            i32.and
            br_if 0 (;@4;)
            local.get 3
            local.set 0
            local.get 2
            local.set 1
            br 1 (;@3;)
          end
          local.get 3
          local.get 2
          i32.load8_u
          local.tee 2
          i32.store8
          local.get 2
          i32.eqz
          br_if 2 (;@1;)
          local.get 0
          i32.const 2
          i32.add
          local.set 3
          block  ;; label = @4
            local.get 1
            i32.const 2
            i32.add
            local.tee 2
            i32.const 3
            i32.and
            br_if 0 (;@4;)
            local.get 3
            local.set 0
            local.get 2
            local.set 1
            br 1 (;@3;)
          end
          local.get 3
          local.get 2
          i32.load8_u
          local.tee 2
          i32.store8
          local.get 2
          i32.eqz
          br_if 2 (;@1;)
          local.get 0
          i32.const 3
          i32.add
          local.set 3
          block  ;; label = @4
            local.get 1
            i32.const 3
            i32.add
            local.tee 2
            i32.const 3
            i32.and
            br_if 0 (;@4;)
            local.get 3
            local.set 0
            local.get 2
            local.set 1
            br 1 (;@3;)
          end
          local.get 3
          local.get 2
          i32.load8_u
          local.tee 2
          i32.store8
          local.get 2
          i32.eqz
          br_if 2 (;@1;)
          local.get 0
          i32.const 4
          i32.add
          local.set 0
          local.get 1
          i32.const 4
          i32.add
          local.set 1
        end
        i32.const 16843008
        local.get 1
        i32.load
        local.tee 2
        i32.sub
        local.get 2
        i32.or
        i32.const -2139062144
        i32.and
        i32.const -2139062144
        i32.ne
        br_if 0 (;@2;)
        loop  ;; label = @3
          local.get 0
          local.get 2
          i32.store
          local.get 0
          i32.const 4
          i32.add
          local.set 0
          i32.const 16843008
          local.get 1
          i32.const 4
          i32.add
          local.tee 1
          i32.load
          local.tee 2
          i32.sub
          local.get 2
          i32.or
          i32.const -2139062144
          i32.and
          i32.const -2139062144
          i32.eq
          br_if 0 (;@3;)
        end
      end
      local.get 0
      local.get 2
      i32.store8
      block  ;; label = @2
        local.get 2
        i32.const 255
        i32.and
        br_if 0 (;@2;)
        local.get 0
        return
      end
      local.get 1
      i32.const 1
      i32.add
      local.set 2
      local.get 0
      local.set 3
      loop  ;; label = @2
        local.get 3
        i32.const 1
        i32.add
        local.tee 3
        local.get 2
        i32.load8_u
        local.tee 0
        i32.store8
        local.get 2
        i32.const 1
        i32.add
        local.set 2
        local.get 0
        br_if 0 (;@2;)
      end
    end
    local.get 3)
  (func (;13;) (type 6) (param i32 i32) (result i32)
    local.get 0
    local.get 1
    call 12
    drop
    local.get 0)
  (func (;14;) (type 0) (param i32) (result i32)
    (local i32 i32 i32)
    local.get 0
    local.set 1
    block  ;; label = @1
      block  ;; label = @2
        local.get 0
        i32.const 3
        i32.and
        i32.eqz
        br_if 0 (;@2;)
        block  ;; label = @3
          local.get 0
          i32.load8_u
          br_if 0 (;@3;)
          local.get 0
          local.get 0
          i32.sub
          return
        end
        local.get 0
        i32.const 1
        i32.add
        local.tee 1
        i32.const 3
        i32.and
        i32.eqz
        br_if 0 (;@2;)
        local.get 1
        i32.load8_u
        i32.eqz
        br_if 1 (;@1;)
        local.get 0
        i32.const 2
        i32.add
        local.tee 1
        i32.const 3
        i32.and
        i32.eqz
        br_if 0 (;@2;)
        local.get 1
        i32.load8_u
        i32.eqz
        br_if 1 (;@1;)
        local.get 0
        i32.const 3
        i32.add
        local.tee 1
        i32.const 3
        i32.and
        i32.eqz
        br_if 0 (;@2;)
        local.get 1
        i32.load8_u
        i32.eqz
        br_if 1 (;@1;)
        local.get 0
        i32.const 4
        i32.add
        local.tee 1
        i32.const 3
        i32.and
        br_if 1 (;@1;)
      end
      local.get 1
      i32.const -4
      i32.add
      local.set 2
      local.get 1
      i32.const -5
      i32.add
      local.set 1
      loop  ;; label = @2
        local.get 1
        i32.const 4
        i32.add
        local.set 1
        i32.const 16843008
        local.get 2
        i32.const 4
        i32.add
        local.tee 2
        i32.load
        local.tee 3
        i32.sub
        local.get 3
        i32.or
        i32.const -2139062144
        i32.and
        i32.const -2139062144
        i32.eq
        br_if 0 (;@2;)
      end
      loop  ;; label = @2
        local.get 1
        i32.const 1
        i32.add
        local.set 1
        local.get 2
        i32.load8_u
        local.set 3
        local.get 2
        i32.const 1
        i32.add
        local.set 2
        local.get 3
        br_if 0 (;@2;)
      end
    end
    local.get 1
    local.get 0
    i32.sub)
  (func (;15;) (type 1)
    unreachable)
  (func (;16;) (type 0) (param i32) (result i32)
    (local i32)
    block  ;; label = @1
      local.get 0
      br_if 0 (;@1;)
      memory.size
      i32.const 65536
      i32.mul
      return
    end
    block  ;; label = @1
      local.get 0
      local.get 0
      i32.const 65536
      i32.div_u
      local.tee 1
      i32.const 65536
      i32.mul
      i32.sub
      br_if 0 (;@1;)
      local.get 0
      i32.const -1
      i32.le_s
      br_if 0 (;@1;)
      block  ;; label = @2
        local.get 1
        memory.grow
        local.tee 0
        i32.const -1
        i32.ne
        br_if 0 (;@2;)
        i32.const 0
        i32.const 48
        i32.store offset=68100
        i32.const -1
        return
      end
      local.get 0
      i32.const 65536
      i32.mul
      return
    end
    call 15
    unreachable)
  (func (;17;) (type 0) (param i32) (result i32)
    local.get 0
    call 18)
  (func (;18;) (type 0) (param i32) (result i32)
    (local i32 i32 i32 i32 i32 i32 i32 i32 i32 i32 i32)
    global.get 0
    i32.const 16
    i32.sub
    local.tee 1
    global.set 0
    block  ;; label = @1
      block  ;; label = @2
        block  ;; label = @3
          block  ;; label = @4
            block  ;; label = @5
              block  ;; label = @6
                block  ;; label = @7
                  block  ;; label = @8
                    block  ;; label = @9
                      block  ;; label = @10
                        block  ;; label = @11
                          block  ;; label = @12
                            block  ;; label = @13
                              i32.const 0
                              i32.load offset=68128
                              local.tee 2
                              br_if 0 (;@13;)
                              block  ;; label = @14
                                i32.const 0
                                i32.load offset=68576
                                local.tee 3
                                br_if 0 (;@14;)
                                i32.const 0
                                i32.const 65536
                                i32.store offset=68584
                                i32.const 0
                                i64.const -1
                                i64.store offset=68588 align=4
                                i32.const 0
                                i32.const 65536
                                i32.store offset=68580
                                i32.const 0
                                local.get 1
                                i32.const 8
                                i32.add
                                i32.const -16
                                i32.and
                                i32.const 1431655768
                                i32.xor
                                local.tee 3
                                i32.store offset=68576
                                i32.const 0
                                i32.const 0
                                i32.store offset=68596
                                i32.const 0
                                i32.const 0
                                i32.store offset=68548
                              end
                              i32.const 131072
                              i32.const 68608
                              i32.lt_u
                              br_if 1 (;@12;)
                              i32.const 0
                              local.set 2
                              i32.const 131072
                              i32.const 68608
                              i32.sub
                              i32.const 89
                              i32.lt_u
                              br_if 0 (;@13;)
                              i32.const 0
                              i32.const 68608
                              i32.store offset=68552
                              i32.const 0
                              i32.const 68608
                              i32.store offset=68120
                              i32.const 0
                              local.get 3
                              i32.store offset=68140
                              i32.const 0
                              i32.const -1
                              i32.store offset=68136
                              i32.const 0
                              i32.const 131072
                              i32.const 68608
                              i32.sub
                              local.tee 3
                              i32.store offset=68556
                              i32.const 0
                              local.get 3
                              i32.store offset=68540
                              i32.const 0
                              local.get 3
                              i32.store offset=68536
                              i32.const -256
                              local.set 3
                              loop  ;; label = @14
                                local.get 3
                                i32.const 68420
                                i32.add
                                local.get 3
                                i32.const 68408
                                i32.add
                                local.tee 4
                                i32.store
                                local.get 4
                                local.get 3
                                i32.const 68400
                                i32.add
                                local.tee 5
                                i32.store
                                local.get 3
                                i32.const 68412
                                i32.add
                                local.get 5
                                i32.store
                                local.get 3
                                i32.const 68428
                                i32.add
                                local.get 3
                                i32.const 68416
                                i32.add
                                local.tee 5
                                i32.store
                                local.get 5
                                local.get 4
                                i32.store
                                local.get 3
                                i32.const 68436
                                i32.add
                                local.get 3
                                i32.const 68424
                                i32.add
                                local.tee 4
                                i32.store
                                local.get 4
                                local.get 5
                                i32.store
                                local.get 3
                                i32.const 68432
                                i32.add
                                local.get 4
                                i32.store
                                local.get 3
                                i32.const 32
                                i32.add
                                local.tee 3
                                br_if 0 (;@14;)
                              end
                              i32.const 131072
                              i32.const -52
                              i32.add
                              i32.const 56
                              i32.store
                              i32.const 0
                              i32.const 0
                              i32.load offset=68592
                              i32.store offset=68132
                              i32.const 0
                              i32.const 68608
                              i32.const -8
                              i32.const 68608
                              i32.sub
                              i32.const 15
                              i32.and
                              local.tee 3
                              i32.add
                              local.tee 2
                              i32.store offset=68128
                              i32.const 0
                              i32.const 131072
                              i32.const 68608
                              i32.sub
                              local.get 3
                              i32.sub
                              i32.const -56
                              i32.add
                              local.tee 3
                              i32.store offset=68116
                              local.get 2
                              local.get 3
                              i32.const 1
                              i32.or
                              i32.store offset=4
                            end
                            block  ;; label = @13
                              block  ;; label = @14
                                local.get 0
                                i32.const 236
                                i32.gt_u
                                br_if 0 (;@14;)
                                block  ;; label = @15
                                  i32.const 0
                                  i32.load offset=68104
                                  local.tee 6
                                  i32.const 16
                                  local.get 0
                                  i32.const 19
                                  i32.add
                                  i32.const 496
                                  i32.and
                                  local.get 0
                                  i32.const 11
                                  i32.lt_u
                                  select
                                  local.tee 5
                                  i32.const 3
                                  i32.shr_u
                                  local.tee 4
                                  i32.shr_u
                                  local.tee 3
                                  i32.const 3
                                  i32.and
                                  i32.eqz
                                  br_if 0 (;@15;)
                                  block  ;; label = @16
                                    block  ;; label = @17
                                      local.get 3
                                      i32.const 1
                                      i32.and
                                      local.get 4
                                      i32.or
                                      i32.const 1
                                      i32.xor
                                      local.tee 7
                                      i32.const 3
                                      i32.shl
                                      local.tee 4
                                      i32.const 68144
                                      i32.add
                                      local.tee 3
                                      local.get 4
                                      i32.load offset=68152
                                      local.tee 5
                                      i32.load offset=8
                                      local.tee 0
                                      i32.ne
                                      br_if 0 (;@17;)
                                      i32.const 0
                                      local.get 6
                                      i32.const -2
                                      local.get 7
                                      i32.rotl
                                      i32.and
                                      i32.store offset=68104
                                      br 1 (;@16;)
                                    end
                                    local.get 3
                                    local.get 0
                                    i32.store offset=8
                                    local.get 0
                                    local.get 3
                                    i32.store offset=12
                                  end
                                  local.get 5
                                  i32.const 8
                                  i32.add
                                  local.set 3
                                  local.get 5
                                  local.get 4
                                  i32.const 3
                                  i32.or
                                  i32.store offset=4
                                  local.get 5
                                  local.get 4
                                  i32.add
                                  local.tee 4
                                  local.get 4
                                  i32.load offset=4
                                  i32.const 1
                                  i32.or
                                  i32.store offset=4
                                  br 14 (;@1;)
                                end
                                local.get 5
                                i32.const 0
                                i32.load offset=68112
                                local.tee 8
                                i32.le_u
                                br_if 1 (;@13;)
                                block  ;; label = @15
                                  local.get 3
                                  i32.eqz
                                  br_if 0 (;@15;)
                                  block  ;; label = @16
                                    block  ;; label = @17
                                      local.get 3
                                      local.get 4
                                      i32.shl
                                      i32.const 2
                                      local.get 4
                                      i32.shl
                                      local.tee 3
                                      i32.const 0
                                      local.get 3
                                      i32.sub
                                      i32.or
                                      i32.and
                                      i32.ctz
                                      local.tee 9
                                      i32.const 3
                                      i32.shl
                                      local.tee 4
                                      i32.const 68144
                                      i32.add
                                      local.tee 0
                                      local.get 4
                                      i32.load offset=68152
                                      local.tee 3
                                      i32.load offset=8
                                      local.tee 7
                                      i32.ne
                                      br_if 0 (;@17;)
                                      i32.const 0
                                      local.get 6
                                      i32.const -2
                                      local.get 9
                                      i32.rotl
                                      i32.and
                                      local.tee 6
                                      i32.store offset=68104
                                      br 1 (;@16;)
                                    end
                                    local.get 0
                                    local.get 7
                                    i32.store offset=8
                                    local.get 7
                                    local.get 0
                                    i32.store offset=12
                                  end
                                  local.get 3
                                  local.get 5
                                  i32.const 3
                                  i32.or
                                  i32.store offset=4
                                  local.get 3
                                  local.get 4
                                  i32.add
                                  local.get 4
                                  local.get 5
                                  i32.sub
                                  local.tee 0
                                  i32.store
                                  local.get 3
                                  local.get 5
                                  i32.add
                                  local.tee 7
                                  local.get 0
                                  i32.const 1
                                  i32.or
                                  i32.store offset=4
                                  block  ;; label = @16
                                    local.get 8
                                    i32.eqz
                                    br_if 0 (;@16;)
                                    local.get 8
                                    i32.const -8
                                    i32.and
                                    i32.const 68144
                                    i32.add
                                    local.set 5
                                    i32.const 0
                                    i32.load offset=68124
                                    local.set 4
                                    block  ;; label = @17
                                      block  ;; label = @18
                                        local.get 6
                                        i32.const 1
                                        local.get 8
                                        i32.const 3
                                        i32.shr_u
                                        i32.shl
                                        local.tee 9
                                        i32.and
                                        br_if 0 (;@18;)
                                        i32.const 0
                                        local.get 6
                                        local.get 9
                                        i32.or
                                        i32.store offset=68104
                                        local.get 5
                                        local.set 9
                                        br 1 (;@17;)
                                      end
                                      local.get 5
                                      i32.load offset=8
                                      local.set 9
                                    end
                                    local.get 9
                                    local.get 4
                                    i32.store offset=12
                                    local.get 5
                                    local.get 4
                                    i32.store offset=8
                                    local.get 4
                                    local.get 5
                                    i32.store offset=12
                                    local.get 4
                                    local.get 9
                                    i32.store offset=8
                                  end
                                  local.get 3
                                  i32.const 8
                                  i32.add
                                  local.set 3
                                  i32.const 0
                                  local.get 7
                                  i32.store offset=68124
                                  i32.const 0
                                  local.get 0
                                  i32.store offset=68112
                                  br 14 (;@1;)
                                end
                                i32.const 0
                                i32.load offset=68108
                                local.tee 10
                                i32.eqz
                                br_if 1 (;@13;)
                                local.get 10
                                i32.ctz
                                i32.const 2
                                i32.shl
                                i32.load offset=68408
                                local.tee 0
                                i32.load offset=4
                                i32.const -8
                                i32.and
                                local.get 5
                                i32.sub
                                local.set 4
                                local.get 0
                                local.set 7
                                block  ;; label = @15
                                  loop  ;; label = @16
                                    block  ;; label = @17
                                      local.get 0
                                      i32.load offset=16
                                      local.tee 3
                                      br_if 0 (;@17;)
                                      local.get 0
                                      i32.load offset=20
                                      local.tee 3
                                      i32.eqz
                                      br_if 2 (;@15;)
                                    end
                                    local.get 3
                                    i32.load offset=4
                                    i32.const -8
                                    i32.and
                                    local.get 5
                                    i32.sub
                                    local.tee 0
                                    local.get 4
                                    local.get 0
                                    local.get 4
                                    i32.lt_u
                                    local.tee 0
                                    select
                                    local.set 4
                                    local.get 3
                                    local.get 7
                                    local.get 0
                                    select
                                    local.set 7
                                    local.get 3
                                    local.set 0
                                    br 0 (;@16;)
                                  end
                                end
                                local.get 7
                                i32.load offset=24
                                local.set 2
                                block  ;; label = @15
                                  local.get 7
                                  i32.load offset=12
                                  local.tee 3
                                  local.get 7
                                  i32.eq
                                  br_if 0 (;@15;)
                                  local.get 7
                                  i32.load offset=8
                                  local.tee 0
                                  local.get 3
                                  i32.store offset=12
                                  local.get 3
                                  local.get 0
                                  i32.store offset=8
                                  br 13 (;@2;)
                                end
                                block  ;; label = @15
                                  block  ;; label = @16
                                    local.get 7
                                    i32.load offset=20
                                    local.tee 0
                                    i32.eqz
                                    br_if 0 (;@16;)
                                    local.get 7
                                    i32.const 20
                                    i32.add
                                    local.set 9
                                    br 1 (;@15;)
                                  end
                                  local.get 7
                                  i32.load offset=16
                                  local.tee 0
                                  i32.eqz
                                  br_if 4 (;@11;)
                                  local.get 7
                                  i32.const 16
                                  i32.add
                                  local.set 9
                                end
                                loop  ;; label = @15
                                  local.get 9
                                  local.set 11
                                  local.get 0
                                  local.tee 3
                                  i32.const 20
                                  i32.add
                                  local.set 9
                                  local.get 3
                                  i32.load offset=20
                                  local.tee 0
                                  br_if 0 (;@15;)
                                  local.get 3
                                  i32.const 16
                                  i32.add
                                  local.set 9
                                  local.get 3
                                  i32.load offset=16
                                  local.tee 0
                                  br_if 0 (;@15;)
                                end
                                local.get 11
                                i32.const 0
                                i32.store
                                br 12 (;@2;)
                              end
                              i32.const -1
                              local.set 5
                              local.get 0
                              i32.const -65
                              i32.gt_u
                              br_if 0 (;@13;)
                              local.get 0
                              i32.const 19
                              i32.add
                              local.tee 3
                              i32.const -16
                              i32.and
                              local.set 5
                              i32.const 0
                              i32.load offset=68108
                              local.tee 10
                              i32.eqz
                              br_if 0 (;@13;)
                              i32.const 31
                              local.set 8
                              block  ;; label = @14
                                local.get 0
                                i32.const 16777196
                                i32.gt_u
                                br_if 0 (;@14;)
                                local.get 5
                                i32.const 38
                                local.get 3
                                i32.const 8
                                i32.shr_u
                                i32.clz
                                local.tee 3
                                i32.sub
                                i32.shr_u
                                i32.const 1
                                i32.and
                                local.get 3
                                i32.const 1
                                i32.shl
                                i32.sub
                                i32.const 62
                                i32.add
                                local.set 8
                              end
                              i32.const 0
                              local.get 5
                              i32.sub
                              local.set 4
                              block  ;; label = @14
                                block  ;; label = @15
                                  block  ;; label = @16
                                    block  ;; label = @17
                                      local.get 8
                                      i32.const 2
                                      i32.shl
                                      i32.load offset=68408
                                      local.tee 0
                                      br_if 0 (;@17;)
                                      i32.const 0
                                      local.set 3
                                      i32.const 0
                                      local.set 9
                                      br 1 (;@16;)
                                    end
                                    i32.const 0
                                    local.set 3
                                    local.get 5
                                    i32.const 0
                                    i32.const 25
                                    local.get 8
                                    i32.const 1
                                    i32.shr_u
                                    i32.sub
                                    local.get 8
                                    i32.const 31
                                    i32.eq
                                    select
                                    i32.shl
                                    local.set 7
                                    i32.const 0
                                    local.set 9
                                    loop  ;; label = @17
                                      block  ;; label = @18
                                        local.get 0
                                        i32.load offset=4
                                        i32.const -8
                                        i32.and
                                        local.get 5
                                        i32.sub
                                        local.tee 6
                                        local.get 4
                                        i32.ge_u
                                        br_if 0 (;@18;)
                                        local.get 6
                                        local.set 4
                                        local.get 0
                                        local.set 9
                                        local.get 6
                                        br_if 0 (;@18;)
                                        i32.const 0
                                        local.set 4
                                        local.get 0
                                        local.set 9
                                        local.get 0
                                        local.set 3
                                        br 3 (;@15;)
                                      end
                                      local.get 3
                                      local.get 0
                                      i32.load offset=20
                                      local.tee 6
                                      local.get 6
                                      local.get 0
                                      local.get 7
                                      i32.const 29
                                      i32.shr_u
                                      i32.const 4
                                      i32.and
                                      i32.add
                                      i32.load offset=16
                                      local.tee 11
                                      i32.eq
                                      select
                                      local.get 3
                                      local.get 6
                                      select
                                      local.set 3
                                      local.get 7
                                      i32.const 1
                                      i32.shl
                                      local.set 7
                                      local.get 11
                                      local.set 0
                                      local.get 11
                                      br_if 0 (;@17;)
                                    end
                                  end
                                  block  ;; label = @16
                                    local.get 3
                                    local.get 9
                                    i32.or
                                    br_if 0 (;@16;)
                                    i32.const 0
                                    local.set 9
                                    i32.const 2
                                    local.get 8
                                    i32.shl
                                    local.tee 3
                                    i32.const 0
                                    local.get 3
                                    i32.sub
                                    i32.or
                                    local.get 10
                                    i32.and
                                    local.tee 3
                                    i32.eqz
                                    br_if 3 (;@13;)
                                    local.get 3
                                    i32.ctz
                                    i32.const 2
                                    i32.shl
                                    i32.load offset=68408
                                    local.set 3
                                  end
                                  local.get 3
                                  i32.eqz
                                  br_if 1 (;@14;)
                                end
                                loop  ;; label = @15
                                  local.get 3
                                  i32.load offset=4
                                  i32.const -8
                                  i32.and
                                  local.get 5
                                  i32.sub
                                  local.tee 6
                                  local.get 4
                                  i32.lt_u
                                  local.set 7
                                  block  ;; label = @16
                                    local.get 3
                                    i32.load offset=16
                                    local.tee 0
                                    br_if 0 (;@16;)
                                    local.get 3
                                    i32.load offset=20
                                    local.set 0
                                  end
                                  local.get 6
                                  local.get 4
                                  local.get 7
                                  select
                                  local.set 4
                                  local.get 3
                                  local.get 9
                                  local.get 7
                                  select
                                  local.set 9
                                  local.get 0
                                  local.set 3
                                  local.get 0
                                  br_if 0 (;@15;)
                                end
                              end
                              local.get 9
                              i32.eqz
                              br_if 0 (;@13;)
                              local.get 4
                              i32.const 0
                              i32.load offset=68112
                              local.get 5
                              i32.sub
                              i32.ge_u
                              br_if 0 (;@13;)
                              local.get 9
                              i32.load offset=24
                              local.set 11
                              block  ;; label = @14
                                local.get 9
                                i32.load offset=12
                                local.tee 3
                                local.get 9
                                i32.eq
                                br_if 0 (;@14;)
                                local.get 9
                                i32.load offset=8
                                local.tee 0
                                local.get 3
                                i32.store offset=12
                                local.get 3
                                local.get 0
                                i32.store offset=8
                                br 11 (;@3;)
                              end
                              block  ;; label = @14
                                block  ;; label = @15
                                  local.get 9
                                  i32.load offset=20
                                  local.tee 0
                                  i32.eqz
                                  br_if 0 (;@15;)
                                  local.get 9
                                  i32.const 20
                                  i32.add
                                  local.set 7
                                  br 1 (;@14;)
                                end
                                local.get 9
                                i32.load offset=16
                                local.tee 0
                                i32.eqz
                                br_if 4 (;@10;)
                                local.get 9
                                i32.const 16
                                i32.add
                                local.set 7
                              end
                              loop  ;; label = @14
                                local.get 7
                                local.set 6
                                local.get 0
                                local.tee 3
                                i32.const 20
                                i32.add
                                local.set 7
                                local.get 3
                                i32.load offset=20
                                local.tee 0
                                br_if 0 (;@14;)
                                local.get 3
                                i32.const 16
                                i32.add
                                local.set 7
                                local.get 3
                                i32.load offset=16
                                local.tee 0
                                br_if 0 (;@14;)
                              end
                              local.get 6
                              i32.const 0
                              i32.store
                              br 10 (;@3;)
                            end
                            block  ;; label = @13
                              i32.const 0
                              i32.load offset=68112
                              local.tee 3
                              local.get 5
                              i32.lt_u
                              br_if 0 (;@13;)
                              i32.const 0
                              i32.load offset=68124
                              local.set 4
                              block  ;; label = @14
                                block  ;; label = @15
                                  local.get 3
                                  local.get 5
                                  i32.sub
                                  local.tee 0
                                  i32.const 16
                                  i32.lt_u
                                  br_if 0 (;@15;)
                                  local.get 4
                                  local.get 5
                                  i32.add
                                  local.tee 7
                                  local.get 0
                                  i32.const 1
                                  i32.or
                                  i32.store offset=4
                                  local.get 4
                                  local.get 3
                                  i32.add
                                  local.get 0
                                  i32.store
                                  local.get 4
                                  local.get 5
                                  i32.const 3
                                  i32.or
                                  i32.store offset=4
                                  br 1 (;@14;)
                                end
                                local.get 4
                                local.get 3
                                i32.const 3
                                i32.or
                                i32.store offset=4
                                local.get 4
                                local.get 3
                                i32.add
                                local.tee 3
                                local.get 3
                                i32.load offset=4
                                i32.const 1
                                i32.or
                                i32.store offset=4
                                i32.const 0
                                local.set 0
                                i32.const 0
                                local.set 7
                              end
                              i32.const 0
                              local.get 0
                              i32.store offset=68112
                              i32.const 0
                              local.get 7
                              i32.store offset=68124
                              local.get 4
                              i32.const 8
                              i32.add
                              local.set 3
                              br 12 (;@1;)
                            end
                            block  ;; label = @13
                              i32.const 0
                              i32.load offset=68116
                              local.tee 0
                              local.get 5
                              i32.le_u
                              br_if 0 (;@13;)
                              local.get 2
                              local.get 5
                              i32.add
                              local.tee 3
                              local.get 0
                              local.get 5
                              i32.sub
                              local.tee 4
                              i32.const 1
                              i32.or
                              i32.store offset=4
                              i32.const 0
                              local.get 3
                              i32.store offset=68128
                              i32.const 0
                              local.get 4
                              i32.store offset=68116
                              local.get 2
                              local.get 5
                              i32.const 3
                              i32.or
                              i32.store offset=4
                              local.get 2
                              i32.const 8
                              i32.add
                              local.set 3
                              br 12 (;@1;)
                            end
                            block  ;; label = @13
                              block  ;; label = @14
                                i32.const 0
                                i32.load offset=68576
                                i32.eqz
                                br_if 0 (;@14;)
                                i32.const 0
                                i32.load offset=68584
                                local.set 4
                                br 1 (;@13;)
                              end
                              i32.const 65536
                              local.set 4
                              i32.const 0
                              i32.const 65536
                              i32.store offset=68584
                              i32.const 0
                              i64.const -1
                              i64.store offset=68588 align=4
                              i32.const 0
                              i32.const 65536
                              i32.store offset=68580
                              i32.const 0
                              local.get 1
                              i32.const 12
                              i32.add
                              i32.const -16
                              i32.and
                              i32.const 1431655768
                              i32.xor
                              i32.store offset=68576
                              i32.const 0
                              i32.const 0
                              i32.store offset=68596
                              i32.const 0
                              i32.const 0
                              i32.store offset=68548
                            end
                            i32.const 0
                            local.set 3
                            block  ;; label = @13
                              local.get 4
                              local.get 5
                              i32.const 71
                              i32.add
                              local.tee 11
                              i32.add
                              local.tee 7
                              i32.const 0
                              local.get 4
                              i32.sub
                              local.tee 6
                              i32.and
                              local.tee 9
                              local.get 5
                              i32.gt_u
                              br_if 0 (;@13;)
                              i32.const 0
                              i32.const 48
                              i32.store offset=68100
                              br 12 (;@1;)
                            end
                            block  ;; label = @13
                              i32.const 0
                              i32.load offset=68544
                              local.tee 3
                              i32.eqz
                              br_if 0 (;@13;)
                              block  ;; label = @14
                                i32.const 0
                                i32.load offset=68536
                                local.tee 4
                                local.get 9
                                i32.add
                                local.tee 8
                                local.get 4
                                i32.le_u
                                br_if 0 (;@14;)
                                local.get 8
                                local.get 3
                                i32.le_u
                                br_if 1 (;@13;)
                              end
                              i32.const 0
                              local.set 3
                              i32.const 0
                              i32.const 48
                              i32.store offset=68100
                              br 12 (;@1;)
                            end
                            i32.const 0
                            i32.load8_u offset=68548
                            i32.const 4
                            i32.and
                            br_if 5 (;@7;)
                            block  ;; label = @13
                              block  ;; label = @14
                                block  ;; label = @15
                                  local.get 2
                                  i32.eqz
                                  br_if 0 (;@15;)
                                  i32.const 68552
                                  local.set 3
                                  loop  ;; label = @16
                                    block  ;; label = @17
                                      local.get 2
                                      local.get 3
                                      i32.load
                                      local.tee 4
                                      i32.lt_u
                                      br_if 0 (;@17;)
                                      local.get 2
                                      local.get 4
                                      local.get 3
                                      i32.load offset=4
                                      i32.add
                                      i32.lt_u
                                      br_if 3 (;@14;)
                                    end
                                    local.get 3
                                    i32.load offset=8
                                    local.tee 3
                                    br_if 0 (;@16;)
                                  end
                                end
                                i32.const 0
                                call 16
                                local.tee 7
                                i32.const -1
                                i32.eq
                                br_if 6 (;@8;)
                                local.get 9
                                local.set 6
                                block  ;; label = @15
                                  i32.const 0
                                  i32.load offset=68580
                                  local.tee 3
                                  i32.const -1
                                  i32.add
                                  local.tee 4
                                  local.get 7
                                  i32.and
                                  i32.eqz
                                  br_if 0 (;@15;)
                                  local.get 9
                                  local.get 7
                                  i32.sub
                                  local.get 4
                                  local.get 7
                                  i32.add
                                  i32.const 0
                                  local.get 3
                                  i32.sub
                                  i32.and
                                  i32.add
                                  local.set 6
                                end
                                local.get 6
                                local.get 5
                                i32.le_u
                                br_if 6 (;@8;)
                                local.get 6
                                i32.const 2147483646
                                i32.gt_u
                                br_if 6 (;@8;)
                                block  ;; label = @15
                                  i32.const 0
                                  i32.load offset=68544
                                  local.tee 3
                                  i32.eqz
                                  br_if 0 (;@15;)
                                  i32.const 0
                                  i32.load offset=68536
                                  local.tee 4
                                  local.get 6
                                  i32.add
                                  local.tee 0
                                  local.get 4
                                  i32.le_u
                                  br_if 7 (;@8;)
                                  local.get 0
                                  local.get 3
                                  i32.gt_u
                                  br_if 7 (;@8;)
                                end
                                local.get 6
                                call 16
                                local.tee 3
                                local.get 7
                                i32.ne
                                br_if 1 (;@13;)
                                br 8 (;@6;)
                              end
                              local.get 7
                              local.get 0
                              i32.sub
                              local.get 6
                              i32.and
                              local.tee 6
                              i32.const 2147483646
                              i32.gt_u
                              br_if 5 (;@8;)
                              local.get 6
                              call 16
                              local.tee 7
                              local.get 3
                              i32.load
                              local.get 3
                              i32.load offset=4
                              i32.add
                              i32.eq
                              br_if 4 (;@9;)
                              local.get 7
                              local.set 3
                            end
                            block  ;; label = @13
                              local.get 6
                              local.get 5
                              i32.const 72
                              i32.add
                              i32.ge_u
                              br_if 0 (;@13;)
                              local.get 3
                              i32.const -1
                              i32.eq
                              br_if 0 (;@13;)
                              block  ;; label = @14
                                local.get 11
                                local.get 6
                                i32.sub
                                i32.const 0
                                i32.load offset=68584
                                local.tee 4
                                i32.add
                                i32.const 0
                                local.get 4
                                i32.sub
                                i32.and
                                local.tee 4
                                i32.const 2147483646
                                i32.le_u
                                br_if 0 (;@14;)
                                local.get 3
                                local.set 7
                                br 8 (;@6;)
                              end
                              block  ;; label = @14
                                local.get 4
                                call 16
                                i32.const -1
                                i32.eq
                                br_if 0 (;@14;)
                                local.get 4
                                local.get 6
                                i32.add
                                local.set 6
                                local.get 3
                                local.set 7
                                br 8 (;@6;)
                              end
                              i32.const 0
                              local.get 6
                              i32.sub
                              call 16
                              drop
                              br 5 (;@8;)
                            end
                            local.get 3
                            local.set 7
                            local.get 3
                            i32.const -1
                            i32.ne
                            br_if 6 (;@6;)
                            br 4 (;@8;)
                          end
                          unreachable
                        end
                        i32.const 0
                        local.set 3
                        br 8 (;@2;)
                      end
                      i32.const 0
                      local.set 3
                      br 6 (;@3;)
                    end
                    local.get 7
                    i32.const -1
                    i32.ne
                    br_if 2 (;@6;)
                  end
                  i32.const 0
                  i32.const 0
                  i32.load offset=68548
                  i32.const 4
                  i32.or
                  i32.store offset=68548
                end
                local.get 9
                i32.const 2147483646
                i32.gt_u
                br_if 1 (;@5;)
                local.get 9
                call 16
                local.set 7
                i32.const 0
                call 16
                local.set 3
                local.get 7
                i32.const -1
                i32.eq
                br_if 1 (;@5;)
                local.get 3
                i32.const -1
                i32.eq
                br_if 1 (;@5;)
                local.get 7
                local.get 3
                i32.ge_u
                br_if 1 (;@5;)
                local.get 3
                local.get 7
                i32.sub
                local.tee 6
                local.get 5
                i32.const 56
                i32.add
                i32.le_u
                br_if 1 (;@5;)
              end
              i32.const 0
              i32.const 0
              i32.load offset=68536
              local.get 6
              i32.add
              local.tee 3
              i32.store offset=68536
              block  ;; label = @6
                local.get 3
                i32.const 0
                i32.load offset=68540
                i32.le_u
                br_if 0 (;@6;)
                i32.const 0
                local.get 3
                i32.store offset=68540
              end
              block  ;; label = @6
                block  ;; label = @7
                  block  ;; label = @8
                    block  ;; label = @9
                      i32.const 0
                      i32.load offset=68128
                      local.tee 4
                      i32.eqz
                      br_if 0 (;@9;)
                      i32.const 68552
                      local.set 3
                      loop  ;; label = @10
                        local.get 7
                        local.get 3
                        i32.load
                        local.tee 0
                        local.get 3
                        i32.load offset=4
                        local.tee 9
                        i32.add
                        i32.eq
                        br_if 2 (;@8;)
                        local.get 3
                        i32.load offset=8
                        local.tee 3
                        br_if 0 (;@10;)
                        br 3 (;@7;)
                      end
                    end
                    block  ;; label = @9
                      block  ;; label = @10
                        i32.const 0
                        i32.load offset=68120
                        local.tee 3
                        i32.eqz
                        br_if 0 (;@10;)
                        local.get 7
                        local.get 3
                        i32.ge_u
                        br_if 1 (;@9;)
                      end
                      i32.const 0
                      local.get 7
                      i32.store offset=68120
                    end
                    i32.const 0
                    local.get 6
                    i32.store offset=68556
                    i32.const 0
                    local.get 7
                    i32.store offset=68552
                    i32.const 0
                    i32.const -1
                    i32.store offset=68136
                    i32.const 0
                    i32.const 0
                    i32.load offset=68576
                    i32.store offset=68140
                    i32.const 0
                    i32.const 0
                    i32.store offset=68564
                    i32.const -256
                    local.set 3
                    loop  ;; label = @9
                      local.get 3
                      i32.const 68420
                      i32.add
                      local.get 3
                      i32.const 68408
                      i32.add
                      local.tee 4
                      i32.store
                      local.get 4
                      local.get 3
                      i32.const 68400
                      i32.add
                      local.tee 0
                      i32.store
                      local.get 3
                      i32.const 68412
                      i32.add
                      local.get 0
                      i32.store
                      local.get 3
                      i32.const 68428
                      i32.add
                      local.get 3
                      i32.const 68416
                      i32.add
                      local.tee 0
                      i32.store
                      local.get 0
                      local.get 4
                      i32.store
                      local.get 3
                      i32.const 68436
                      i32.add
                      local.get 3
                      i32.const 68424
                      i32.add
                      local.tee 4
                      i32.store
                      local.get 4
                      local.get 0
                      i32.store
                      local.get 3
                      i32.const 68432
                      i32.add
                      local.get 4
                      i32.store
                      local.get 3
                      i32.const 32
                      i32.add
                      local.tee 3
                      br_if 0 (;@9;)
                    end
                    local.get 7
                    i32.const -8
                    local.get 7
                    i32.sub
                    i32.const 15
                    i32.and
                    local.tee 3
                    i32.add
                    local.tee 4
                    local.get 6
                    i32.const -56
                    i32.add
                    local.tee 0
                    local.get 3
                    i32.sub
                    local.tee 3
                    i32.const 1
                    i32.or
                    i32.store offset=4
                    i32.const 0
                    i32.const 0
                    i32.load offset=68592
                    i32.store offset=68132
                    i32.const 0
                    local.get 3
                    i32.store offset=68116
                    i32.const 0
                    local.get 4
                    i32.store offset=68128
                    local.get 7
                    local.get 0
                    i32.add
                    i32.const 56
                    i32.store offset=4
                    br 2 (;@6;)
                  end
                  local.get 4
                  local.get 7
                  i32.ge_u
                  br_if 0 (;@7;)
                  local.get 4
                  local.get 0
                  i32.lt_u
                  br_if 0 (;@7;)
                  local.get 3
                  i32.load offset=12
                  i32.const 8
                  i32.and
                  br_if 0 (;@7;)
                  local.get 4
                  i32.const -8
                  local.get 4
                  i32.sub
                  i32.const 15
                  i32.and
                  local.tee 0
                  i32.add
                  local.tee 7
                  i32.const 0
                  i32.load offset=68116
                  local.get 6
                  i32.add
                  local.tee 11
                  local.get 0
                  i32.sub
                  local.tee 0
                  i32.const 1
                  i32.or
                  i32.store offset=4
                  local.get 3
                  local.get 9
                  local.get 6
                  i32.add
                  i32.store offset=4
                  i32.const 0
                  i32.const 0
                  i32.load offset=68592
                  i32.store offset=68132
                  i32.const 0
                  local.get 0
                  i32.store offset=68116
                  i32.const 0
                  local.get 7
                  i32.store offset=68128
                  local.get 4
                  local.get 11
                  i32.add
                  i32.const 56
                  i32.store offset=4
                  br 1 (;@6;)
                end
                block  ;; label = @7
                  local.get 7
                  i32.const 0
                  i32.load offset=68120
                  i32.ge_u
                  br_if 0 (;@7;)
                  i32.const 0
                  local.get 7
                  i32.store offset=68120
                end
                local.get 7
                local.get 6
                i32.add
                local.set 0
                i32.const 68552
                local.set 3
                block  ;; label = @7
                  block  ;; label = @8
                    loop  ;; label = @9
                      local.get 3
                      i32.load
                      local.tee 9
                      local.get 0
                      i32.eq
                      br_if 1 (;@8;)
                      local.get 3
                      i32.load offset=8
                      local.tee 3
                      br_if 0 (;@9;)
                      br 2 (;@7;)
                    end
                  end
                  local.get 3
                  i32.load8_u offset=12
                  i32.const 8
                  i32.and
                  i32.eqz
                  br_if 3 (;@4;)
                end
                i32.const 68552
                local.set 3
                block  ;; label = @7
                  loop  ;; label = @8
                    block  ;; label = @9
                      local.get 4
                      local.get 3
                      i32.load
                      local.tee 0
                      i32.lt_u
                      br_if 0 (;@9;)
                      local.get 4
                      local.get 0
                      local.get 3
                      i32.load offset=4
                      i32.add
                      local.tee 0
                      i32.lt_u
                      br_if 2 (;@7;)
                    end
                    local.get 3
                    i32.load offset=8
                    local.set 3
                    br 0 (;@8;)
                  end
                end
                local.get 7
                i32.const -8
                local.get 7
                i32.sub
                i32.const 15
                i32.and
                local.tee 3
                i32.add
                local.tee 11
                local.get 6
                i32.const -56
                i32.add
                local.tee 9
                local.get 3
                i32.sub
                local.tee 3
                i32.const 1
                i32.or
                i32.store offset=4
                local.get 7
                local.get 9
                i32.add
                i32.const 56
                i32.store offset=4
                local.get 4
                local.get 0
                i32.const 55
                local.get 0
                i32.sub
                i32.const 15
                i32.and
                i32.add
                i32.const -63
                i32.add
                local.tee 9
                local.get 9
                local.get 4
                i32.const 16
                i32.add
                i32.lt_u
                select
                local.tee 9
                i32.const 35
                i32.store offset=4
                i32.const 0
                i32.const 0
                i32.load offset=68592
                i32.store offset=68132
                i32.const 0
                local.get 3
                i32.store offset=68116
                i32.const 0
                local.get 11
                i32.store offset=68128
                local.get 9
                i32.const 0
                i64.load offset=68560 align=4
                i64.store offset=16 align=4
                local.get 9
                i32.const 0
                i64.load offset=68552 align=4
                i64.store offset=8 align=4
                i32.const 0
                local.get 9
                i32.const 8
                i32.add
                i32.store offset=68560
                i32.const 0
                local.get 6
                i32.store offset=68556
                i32.const 0
                local.get 7
                i32.store offset=68552
                i32.const 0
                i32.const 0
                i32.store offset=68564
                local.get 9
                i32.const 36
                i32.add
                local.set 3
                loop  ;; label = @7
                  local.get 3
                  i32.const 7
                  i32.store
                  local.get 3
                  i32.const 4
                  i32.add
                  local.tee 3
                  local.get 0
                  i32.lt_u
                  br_if 0 (;@7;)
                end
                local.get 9
                local.get 4
                i32.eq
                br_if 0 (;@6;)
                local.get 9
                local.get 9
                i32.load offset=4
                i32.const -2
                i32.and
                i32.store offset=4
                local.get 9
                local.get 9
                local.get 4
                i32.sub
                local.tee 7
                i32.store
                local.get 4
                local.get 7
                i32.const 1
                i32.or
                i32.store offset=4
                block  ;; label = @7
                  block  ;; label = @8
                    local.get 7
                    i32.const 255
                    i32.gt_u
                    br_if 0 (;@8;)
                    local.get 7
                    i32.const 248
                    i32.and
                    i32.const 68144
                    i32.add
                    local.set 3
                    block  ;; label = @9
                      block  ;; label = @10
                        i32.const 0
                        i32.load offset=68104
                        local.tee 0
                        i32.const 1
                        local.get 7
                        i32.const 3
                        i32.shr_u
                        i32.shl
                        local.tee 7
                        i32.and
                        br_if 0 (;@10;)
                        i32.const 0
                        local.get 0
                        local.get 7
                        i32.or
                        i32.store offset=68104
                        local.get 3
                        local.set 0
                        br 1 (;@9;)
                      end
                      local.get 3
                      i32.load offset=8
                      local.set 0
                    end
                    local.get 0
                    local.get 4
                    i32.store offset=12
                    local.get 3
                    local.get 4
                    i32.store offset=8
                    i32.const 12
                    local.set 7
                    i32.const 8
                    local.set 9
                    br 1 (;@7;)
                  end
                  i32.const 31
                  local.set 3
                  block  ;; label = @8
                    local.get 7
                    i32.const 16777215
                    i32.gt_u
                    br_if 0 (;@8;)
                    local.get 7
                    i32.const 38
                    local.get 7
                    i32.const 8
                    i32.shr_u
                    i32.clz
                    local.tee 3
                    i32.sub
                    i32.shr_u
                    i32.const 1
                    i32.and
                    local.get 3
                    i32.const 1
                    i32.shl
                    i32.or
                    i32.const 62
                    i32.xor
                    local.set 3
                  end
                  local.get 4
                  local.get 3
                  i32.store offset=28
                  local.get 4
                  i64.const 0
                  i64.store offset=16 align=4
                  local.get 3
                  i32.const 2
                  i32.shl
                  i32.const 68408
                  i32.add
                  local.set 0
                  block  ;; label = @8
                    block  ;; label = @9
                      block  ;; label = @10
                        i32.const 0
                        i32.load offset=68108
                        local.tee 9
                        i32.const 1
                        local.get 3
                        i32.shl
                        local.tee 6
                        i32.and
                        br_if 0 (;@10;)
                        local.get 0
                        local.get 4
                        i32.store
                        i32.const 0
                        local.get 9
                        local.get 6
                        i32.or
                        i32.store offset=68108
                        local.get 4
                        local.get 0
                        i32.store offset=24
                        br 1 (;@9;)
                      end
                      local.get 7
                      i32.const 0
                      i32.const 25
                      local.get 3
                      i32.const 1
                      i32.shr_u
                      i32.sub
                      local.get 3
                      i32.const 31
                      i32.eq
                      select
                      i32.shl
                      local.set 3
                      local.get 0
                      i32.load
                      local.set 9
                      loop  ;; label = @10
                        local.get 9
                        local.tee 0
                        i32.load offset=4
                        i32.const -8
                        i32.and
                        local.get 7
                        i32.eq
                        br_if 2 (;@8;)
                        local.get 3
                        i32.const 29
                        i32.shr_u
                        local.set 9
                        local.get 3
                        i32.const 1
                        i32.shl
                        local.set 3
                        local.get 0
                        local.get 9
                        i32.const 4
                        i32.and
                        i32.add
                        local.tee 6
                        i32.load offset=16
                        local.tee 9
                        br_if 0 (;@10;)
                      end
                      local.get 6
                      i32.const 16
                      i32.add
                      local.get 4
                      i32.store
                      local.get 4
                      local.get 0
                      i32.store offset=24
                    end
                    i32.const 8
                    local.set 7
                    i32.const 12
                    local.set 9
                    local.get 4
                    local.set 0
                    local.get 4
                    local.set 3
                    br 1 (;@7;)
                  end
                  local.get 0
                  i32.load offset=8
                  local.set 3
                  local.get 0
                  local.get 4
                  i32.store offset=8
                  local.get 3
                  local.get 4
                  i32.store offset=12
                  local.get 4
                  local.get 3
                  i32.store offset=8
                  i32.const 0
                  local.set 3
                  i32.const 24
                  local.set 7
                  i32.const 12
                  local.set 9
                end
                local.get 4
                local.get 9
                i32.add
                local.get 0
                i32.store
                local.get 4
                local.get 7
                i32.add
                local.get 3
                i32.store
              end
              i32.const 0
              i32.load offset=68116
              local.tee 3
              local.get 5
              i32.le_u
              br_if 0 (;@5;)
              i32.const 0
              i32.load offset=68128
              local.tee 4
              local.get 5
              i32.add
              local.tee 0
              local.get 3
              local.get 5
              i32.sub
              local.tee 3
              i32.const 1
              i32.or
              i32.store offset=4
              i32.const 0
              local.get 3
              i32.store offset=68116
              i32.const 0
              local.get 0
              i32.store offset=68128
              local.get 4
              local.get 5
              i32.const 3
              i32.or
              i32.store offset=4
              local.get 4
              i32.const 8
              i32.add
              local.set 3
              br 4 (;@1;)
            end
            i32.const 0
            local.set 3
            i32.const 0
            i32.const 48
            i32.store offset=68100
            br 3 (;@1;)
          end
          local.get 3
          local.get 7
          i32.store
          local.get 3
          local.get 3
          i32.load offset=4
          local.get 6
          i32.add
          i32.store offset=4
          local.get 7
          local.get 9
          local.get 5
          call 19
          local.set 3
          br 2 (;@1;)
        end
        block  ;; label = @3
          local.get 11
          i32.eqz
          br_if 0 (;@3;)
          block  ;; label = @4
            block  ;; label = @5
              local.get 9
              local.get 9
              i32.load offset=28
              local.tee 7
              i32.const 2
              i32.shl
              local.tee 0
              i32.load offset=68408
              i32.ne
              br_if 0 (;@5;)
              local.get 0
              i32.const 68408
              i32.add
              local.get 3
              i32.store
              local.get 3
              br_if 1 (;@4;)
              i32.const 0
              local.get 10
              i32.const -2
              local.get 7
              i32.rotl
              i32.and
              local.tee 10
              i32.store offset=68108
              br 2 (;@3;)
            end
            block  ;; label = @5
              block  ;; label = @6
                local.get 11
                i32.load offset=16
                local.get 9
                i32.ne
                br_if 0 (;@6;)
                local.get 11
                local.get 3
                i32.store offset=16
                br 1 (;@5;)
              end
              local.get 11
              local.get 3
              i32.store offset=20
            end
            local.get 3
            i32.eqz
            br_if 1 (;@3;)
          end
          local.get 3
          local.get 11
          i32.store offset=24
          block  ;; label = @4
            local.get 9
            i32.load offset=16
            local.tee 0
            i32.eqz
            br_if 0 (;@4;)
            local.get 3
            local.get 0
            i32.store offset=16
            local.get 0
            local.get 3
            i32.store offset=24
          end
          local.get 9
          i32.load offset=20
          local.tee 0
          i32.eqz
          br_if 0 (;@3;)
          local.get 3
          local.get 0
          i32.store offset=20
          local.get 0
          local.get 3
          i32.store offset=24
        end
        block  ;; label = @3
          block  ;; label = @4
            local.get 4
            i32.const 15
            i32.gt_u
            br_if 0 (;@4;)
            local.get 9
            local.get 4
            local.get 5
            i32.or
            local.tee 3
            i32.const 3
            i32.or
            i32.store offset=4
            local.get 9
            local.get 3
            i32.add
            local.tee 3
            local.get 3
            i32.load offset=4
            i32.const 1
            i32.or
            i32.store offset=4
            br 1 (;@3;)
          end
          local.get 9
          local.get 5
          i32.add
          local.tee 7
          local.get 4
          i32.const 1
          i32.or
          i32.store offset=4
          local.get 9
          local.get 5
          i32.const 3
          i32.or
          i32.store offset=4
          local.get 7
          local.get 4
          i32.add
          local.get 4
          i32.store
          block  ;; label = @4
            local.get 4
            i32.const 255
            i32.gt_u
            br_if 0 (;@4;)
            local.get 4
            i32.const 248
            i32.and
            i32.const 68144
            i32.add
            local.set 3
            block  ;; label = @5
              block  ;; label = @6
                i32.const 0
                i32.load offset=68104
                local.tee 5
                i32.const 1
                local.get 4
                i32.const 3
                i32.shr_u
                i32.shl
                local.tee 4
                i32.and
                br_if 0 (;@6;)
                i32.const 0
                local.get 5
                local.get 4
                i32.or
                i32.store offset=68104
                local.get 3
                local.set 4
                br 1 (;@5;)
              end
              local.get 3
              i32.load offset=8
              local.set 4
            end
            local.get 4
            local.get 7
            i32.store offset=12
            local.get 3
            local.get 7
            i32.store offset=8
            local.get 7
            local.get 3
            i32.store offset=12
            local.get 7
            local.get 4
            i32.store offset=8
            br 1 (;@3;)
          end
          i32.const 31
          local.set 3
          block  ;; label = @4
            local.get 4
            i32.const 16777215
            i32.gt_u
            br_if 0 (;@4;)
            local.get 4
            i32.const 38
            local.get 4
            i32.const 8
            i32.shr_u
            i32.clz
            local.tee 3
            i32.sub
            i32.shr_u
            i32.const 1
            i32.and
            local.get 3
            i32.const 1
            i32.shl
            i32.or
            i32.const 62
            i32.xor
            local.set 3
          end
          local.get 7
          local.get 3
          i32.store offset=28
          local.get 7
          i64.const 0
          i64.store offset=16 align=4
          local.get 3
          i32.const 2
          i32.shl
          i32.const 68408
          i32.add
          local.set 5
          block  ;; label = @4
            local.get 10
            i32.const 1
            local.get 3
            i32.shl
            local.tee 0
            i32.and
            br_if 0 (;@4;)
            local.get 5
            local.get 7
            i32.store
            i32.const 0
            local.get 10
            local.get 0
            i32.or
            i32.store offset=68108
            local.get 7
            local.get 5
            i32.store offset=24
            local.get 7
            local.get 7
            i32.store offset=8
            local.get 7
            local.get 7
            i32.store offset=12
            br 1 (;@3;)
          end
          local.get 4
          i32.const 0
          i32.const 25
          local.get 3
          i32.const 1
          i32.shr_u
          i32.sub
          local.get 3
          i32.const 31
          i32.eq
          select
          i32.shl
          local.set 3
          local.get 5
          i32.load
          local.set 0
          block  ;; label = @4
            loop  ;; label = @5
              local.get 0
              local.tee 5
              i32.load offset=4
              i32.const -8
              i32.and
              local.get 4
              i32.eq
              br_if 1 (;@4;)
              local.get 3
              i32.const 29
              i32.shr_u
              local.set 0
              local.get 3
              i32.const 1
              i32.shl
              local.set 3
              local.get 5
              local.get 0
              i32.const 4
              i32.and
              i32.add
              local.tee 6
              i32.load offset=16
              local.tee 0
              br_if 0 (;@5;)
            end
            local.get 6
            i32.const 16
            i32.add
            local.get 7
            i32.store
            local.get 7
            local.get 5
            i32.store offset=24
            local.get 7
            local.get 7
            i32.store offset=12
            local.get 7
            local.get 7
            i32.store offset=8
            br 1 (;@3;)
          end
          local.get 5
          i32.load offset=8
          local.tee 3
          local.get 7
          i32.store offset=12
          local.get 5
          local.get 7
          i32.store offset=8
          local.get 7
          i32.const 0
          i32.store offset=24
          local.get 7
          local.get 5
          i32.store offset=12
          local.get 7
          local.get 3
          i32.store offset=8
        end
        local.get 9
        i32.const 8
        i32.add
        local.set 3
        br 1 (;@1;)
      end
      block  ;; label = @2
        local.get 2
        i32.eqz
        br_if 0 (;@2;)
        block  ;; label = @3
          block  ;; label = @4
            local.get 7
            local.get 7
            i32.load offset=28
            local.tee 9
            i32.const 2
            i32.shl
            local.tee 0
            i32.load offset=68408
            i32.ne
            br_if 0 (;@4;)
            local.get 0
            i32.const 68408
            i32.add
            local.get 3
            i32.store
            local.get 3
            br_if 1 (;@3;)
            i32.const 0
            local.get 10
            i32.const -2
            local.get 9
            i32.rotl
            i32.and
            i32.store offset=68108
            br 2 (;@2;)
          end
          block  ;; label = @4
            block  ;; label = @5
              local.get 2
              i32.load offset=16
              local.get 7
              i32.ne
              br_if 0 (;@5;)
              local.get 2
              local.get 3
              i32.store offset=16
              br 1 (;@4;)
            end
            local.get 2
            local.get 3
            i32.store offset=20
          end
          local.get 3
          i32.eqz
          br_if 1 (;@2;)
        end
        local.get 3
        local.get 2
        i32.store offset=24
        block  ;; label = @3
          local.get 7
          i32.load offset=16
          local.tee 0
          i32.eqz
          br_if 0 (;@3;)
          local.get 3
          local.get 0
          i32.store offset=16
          local.get 0
          local.get 3
          i32.store offset=24
        end
        local.get 7
        i32.load offset=20
        local.tee 0
        i32.eqz
        br_if 0 (;@2;)
        local.get 3
        local.get 0
        i32.store offset=20
        local.get 0
        local.get 3
        i32.store offset=24
      end
      block  ;; label = @2
        block  ;; label = @3
          local.get 4
          i32.const 15
          i32.gt_u
          br_if 0 (;@3;)
          local.get 7
          local.get 4
          local.get 5
          i32.or
          local.tee 3
          i32.const 3
          i32.or
          i32.store offset=4
          local.get 7
          local.get 3
          i32.add
          local.tee 3
          local.get 3
          i32.load offset=4
          i32.const 1
          i32.or
          i32.store offset=4
          br 1 (;@2;)
        end
        local.get 7
        local.get 5
        i32.add
        local.tee 0
        local.get 4
        i32.const 1
        i32.or
        i32.store offset=4
        local.get 7
        local.get 5
        i32.const 3
        i32.or
        i32.store offset=4
        local.get 0
        local.get 4
        i32.add
        local.get 4
        i32.store
        block  ;; label = @3
          local.get 8
          i32.eqz
          br_if 0 (;@3;)
          local.get 8
          i32.const -8
          i32.and
          i32.const 68144
          i32.add
          local.set 5
          i32.const 0
          i32.load offset=68124
          local.set 3
          block  ;; label = @4
            block  ;; label = @5
              i32.const 1
              local.get 8
              i32.const 3
              i32.shr_u
              i32.shl
              local.tee 9
              local.get 6
              i32.and
              br_if 0 (;@5;)
              i32.const 0
              local.get 9
              local.get 6
              i32.or
              i32.store offset=68104
              local.get 5
              local.set 9
              br 1 (;@4;)
            end
            local.get 5
            i32.load offset=8
            local.set 9
          end
          local.get 9
          local.get 3
          i32.store offset=12
          local.get 5
          local.get 3
          i32.store offset=8
          local.get 3
          local.get 5
          i32.store offset=12
          local.get 3
          local.get 9
          i32.store offset=8
        end
        i32.const 0
        local.get 0
        i32.store offset=68124
        i32.const 0
        local.get 4
        i32.store offset=68112
      end
      local.get 7
      i32.const 8
      i32.add
      local.set 3
    end
    local.get 1
    i32.const 16
    i32.add
    global.set 0
    local.get 3)
  (func (;19;) (type 4) (param i32 i32 i32) (result i32)
    (local i32 i32 i32 i32 i32 i32 i32)
    local.get 0
    i32.const -8
    local.get 0
    i32.sub
    i32.const 15
    i32.and
    i32.add
    local.tee 3
    local.get 2
    i32.const 3
    i32.or
    i32.store offset=4
    local.get 1
    i32.const -8
    local.get 1
    i32.sub
    i32.const 15
    i32.and
    i32.add
    local.tee 4
    local.get 3
    local.get 2
    i32.add
    local.tee 5
    i32.sub
    local.set 0
    block  ;; label = @1
      block  ;; label = @2
        local.get 4
        i32.const 0
        i32.load offset=68128
        i32.ne
        br_if 0 (;@2;)
        i32.const 0
        local.get 5
        i32.store offset=68128
        i32.const 0
        i32.const 0
        i32.load offset=68116
        local.get 0
        i32.add
        local.tee 2
        i32.store offset=68116
        local.get 5
        local.get 2
        i32.const 1
        i32.or
        i32.store offset=4
        br 1 (;@1;)
      end
      block  ;; label = @2
        local.get 4
        i32.const 0
        i32.load offset=68124
        i32.ne
        br_if 0 (;@2;)
        i32.const 0
        local.get 5
        i32.store offset=68124
        i32.const 0
        i32.const 0
        i32.load offset=68112
        local.get 0
        i32.add
        local.tee 2
        i32.store offset=68112
        local.get 5
        local.get 2
        i32.const 1
        i32.or
        i32.store offset=4
        local.get 5
        local.get 2
        i32.add
        local.get 2
        i32.store
        br 1 (;@1;)
      end
      block  ;; label = @2
        local.get 4
        i32.load offset=4
        local.tee 1
        i32.const 3
        i32.and
        i32.const 1
        i32.ne
        br_if 0 (;@2;)
        local.get 1
        i32.const -8
        i32.and
        local.set 6
        local.get 4
        i32.load offset=12
        local.set 2
        block  ;; label = @3
          block  ;; label = @4
            local.get 1
            i32.const 255
            i32.gt_u
            br_if 0 (;@4;)
            block  ;; label = @5
              local.get 2
              local.get 4
              i32.load offset=8
              local.tee 7
              i32.ne
              br_if 0 (;@5;)
              i32.const 0
              i32.const 0
              i32.load offset=68104
              i32.const -2
              local.get 1
              i32.const 3
              i32.shr_u
              i32.rotl
              i32.and
              i32.store offset=68104
              br 2 (;@3;)
            end
            local.get 2
            local.get 7
            i32.store offset=8
            local.get 7
            local.get 2
            i32.store offset=12
            br 1 (;@3;)
          end
          local.get 4
          i32.load offset=24
          local.set 8
          block  ;; label = @4
            block  ;; label = @5
              local.get 2
              local.get 4
              i32.eq
              br_if 0 (;@5;)
              local.get 4
              i32.load offset=8
              local.tee 1
              local.get 2
              i32.store offset=12
              local.get 2
              local.get 1
              i32.store offset=8
              br 1 (;@4;)
            end
            block  ;; label = @5
              block  ;; label = @6
                block  ;; label = @7
                  local.get 4
                  i32.load offset=20
                  local.tee 1
                  i32.eqz
                  br_if 0 (;@7;)
                  local.get 4
                  i32.const 20
                  i32.add
                  local.set 7
                  br 1 (;@6;)
                end
                local.get 4
                i32.load offset=16
                local.tee 1
                i32.eqz
                br_if 1 (;@5;)
                local.get 4
                i32.const 16
                i32.add
                local.set 7
              end
              loop  ;; label = @6
                local.get 7
                local.set 9
                local.get 1
                local.tee 2
                i32.const 20
                i32.add
                local.set 7
                local.get 2
                i32.load offset=20
                local.tee 1
                br_if 0 (;@6;)
                local.get 2
                i32.const 16
                i32.add
                local.set 7
                local.get 2
                i32.load offset=16
                local.tee 1
                br_if 0 (;@6;)
              end
              local.get 9
              i32.const 0
              i32.store
              br 1 (;@4;)
            end
            i32.const 0
            local.set 2
          end
          local.get 8
          i32.eqz
          br_if 0 (;@3;)
          block  ;; label = @4
            block  ;; label = @5
              local.get 4
              local.get 4
              i32.load offset=28
              local.tee 7
              i32.const 2
              i32.shl
              local.tee 1
              i32.load offset=68408
              i32.ne
              br_if 0 (;@5;)
              local.get 1
              i32.const 68408
              i32.add
              local.get 2
              i32.store
              local.get 2
              br_if 1 (;@4;)
              i32.const 0
              i32.const 0
              i32.load offset=68108
              i32.const -2
              local.get 7
              i32.rotl
              i32.and
              i32.store offset=68108
              br 2 (;@3;)
            end
            block  ;; label = @5
              block  ;; label = @6
                local.get 8
                i32.load offset=16
                local.get 4
                i32.ne
                br_if 0 (;@6;)
                local.get 8
                local.get 2
                i32.store offset=16
                br 1 (;@5;)
              end
              local.get 8
              local.get 2
              i32.store offset=20
            end
            local.get 2
            i32.eqz
            br_if 1 (;@3;)
          end
          local.get 2
          local.get 8
          i32.store offset=24
          block  ;; label = @4
            local.get 4
            i32.load offset=16
            local.tee 1
            i32.eqz
            br_if 0 (;@4;)
            local.get 2
            local.get 1
            i32.store offset=16
            local.get 1
            local.get 2
            i32.store offset=24
          end
          local.get 4
          i32.load offset=20
          local.tee 1
          i32.eqz
          br_if 0 (;@3;)
          local.get 2
          local.get 1
          i32.store offset=20
          local.get 1
          local.get 2
          i32.store offset=24
        end
        local.get 6
        local.get 0
        i32.add
        local.set 0
        local.get 4
        local.get 6
        i32.add
        local.tee 4
        i32.load offset=4
        local.set 1
      end
      local.get 4
      local.get 1
      i32.const -2
      i32.and
      i32.store offset=4
      local.get 5
      local.get 0
      i32.add
      local.get 0
      i32.store
      local.get 5
      local.get 0
      i32.const 1
      i32.or
      i32.store offset=4
      block  ;; label = @2
        local.get 0
        i32.const 255
        i32.gt_u
        br_if 0 (;@2;)
        local.get 0
        i32.const 248
        i32.and
        i32.const 68144
        i32.add
        local.set 2
        block  ;; label = @3
          block  ;; label = @4
            i32.const 0
            i32.load offset=68104
            local.tee 1
            i32.const 1
            local.get 0
            i32.const 3
            i32.shr_u
            i32.shl
            local.tee 0
            i32.and
            br_if 0 (;@4;)
            i32.const 0
            local.get 1
            local.get 0
            i32.or
            i32.store offset=68104
            local.get 2
            local.set 0
            br 1 (;@3;)
          end
          local.get 2
          i32.load offset=8
          local.set 0
        end
        local.get 0
        local.get 5
        i32.store offset=12
        local.get 2
        local.get 5
        i32.store offset=8
        local.get 5
        local.get 2
        i32.store offset=12
        local.get 5
        local.get 0
        i32.store offset=8
        br 1 (;@1;)
      end
      i32.const 31
      local.set 2
      block  ;; label = @2
        local.get 0
        i32.const 16777215
        i32.gt_u
        br_if 0 (;@2;)
        local.get 0
        i32.const 38
        local.get 0
        i32.const 8
        i32.shr_u
        i32.clz
        local.tee 2
        i32.sub
        i32.shr_u
        i32.const 1
        i32.and
        local.get 2
        i32.const 1
        i32.shl
        i32.or
        i32.const 62
        i32.xor
        local.set 2
      end
      local.get 5
      local.get 2
      i32.store offset=28
      local.get 5
      i64.const 0
      i64.store offset=16 align=4
      local.get 2
      i32.const 2
      i32.shl
      i32.const 68408
      i32.add
      local.set 1
      block  ;; label = @2
        i32.const 0
        i32.load offset=68108
        local.tee 7
        i32.const 1
        local.get 2
        i32.shl
        local.tee 4
        i32.and
        br_if 0 (;@2;)
        local.get 1
        local.get 5
        i32.store
        i32.const 0
        local.get 7
        local.get 4
        i32.or
        i32.store offset=68108
        local.get 5
        local.get 1
        i32.store offset=24
        local.get 5
        local.get 5
        i32.store offset=8
        local.get 5
        local.get 5
        i32.store offset=12
        br 1 (;@1;)
      end
      local.get 0
      i32.const 0
      i32.const 25
      local.get 2
      i32.const 1
      i32.shr_u
      i32.sub
      local.get 2
      i32.const 31
      i32.eq
      select
      i32.shl
      local.set 2
      local.get 1
      i32.load
      local.set 7
      block  ;; label = @2
        loop  ;; label = @3
          local.get 7
          local.tee 1
          i32.load offset=4
          i32.const -8
          i32.and
          local.get 0
          i32.eq
          br_if 1 (;@2;)
          local.get 2
          i32.const 29
          i32.shr_u
          local.set 7
          local.get 2
          i32.const 1
          i32.shl
          local.set 2
          local.get 1
          local.get 7
          i32.const 4
          i32.and
          i32.add
          local.tee 4
          i32.load offset=16
          local.tee 7
          br_if 0 (;@3;)
        end
        local.get 4
        i32.const 16
        i32.add
        local.get 5
        i32.store
        local.get 5
        local.get 1
        i32.store offset=24
        local.get 5
        local.get 5
        i32.store offset=12
        local.get 5
        local.get 5
        i32.store offset=8
        br 1 (;@1;)
      end
      local.get 1
      i32.load offset=8
      local.tee 2
      local.get 5
      i32.store offset=12
      local.get 1
      local.get 5
      i32.store offset=8
      local.get 5
      i32.const 0
      i32.store offset=24
      local.get 5
      local.get 1
      i32.store offset=12
      local.get 5
      local.get 2
      i32.store offset=8
    end
    local.get 3
    i32.const 8
    i32.add)
  (func (;20;) (type 7) (param i32)
    local.get 0
    call 21)
  (func (;21;) (type 7) (param i32)
    (local i32 i32 i32 i32 i32 i32 i32 i32)
    block  ;; label = @1
      local.get 0
      i32.eqz
      br_if 0 (;@1;)
      local.get 0
      i32.const -8
      i32.add
      local.tee 1
      local.get 0
      i32.const -4
      i32.add
      i32.load
      local.tee 2
      i32.const -8
      i32.and
      local.tee 0
      i32.add
      local.set 3
      block  ;; label = @2
        local.get 2
        i32.const 1
        i32.and
        br_if 0 (;@2;)
        local.get 2
        i32.const 2
        i32.and
        i32.eqz
        br_if 1 (;@1;)
        local.get 1
        local.get 1
        i32.load
        local.tee 4
        i32.sub
        local.tee 1
        i32.const 0
        i32.load offset=68120
        i32.lt_u
        br_if 1 (;@1;)
        local.get 4
        local.get 0
        i32.add
        local.set 0
        block  ;; label = @3
          block  ;; label = @4
            block  ;; label = @5
              block  ;; label = @6
                local.get 1
                i32.const 0
                i32.load offset=68124
                i32.eq
                br_if 0 (;@6;)
                local.get 1
                i32.load offset=12
                local.set 2
                block  ;; label = @7
                  local.get 4
                  i32.const 255
                  i32.gt_u
                  br_if 0 (;@7;)
                  local.get 2
                  local.get 1
                  i32.load offset=8
                  local.tee 5
                  i32.ne
                  br_if 2 (;@5;)
                  i32.const 0
                  i32.const 0
                  i32.load offset=68104
                  i32.const -2
                  local.get 4
                  i32.const 3
                  i32.shr_u
                  i32.rotl
                  i32.and
                  i32.store offset=68104
                  br 5 (;@2;)
                end
                local.get 1
                i32.load offset=24
                local.set 6
                block  ;; label = @7
                  local.get 2
                  local.get 1
                  i32.eq
                  br_if 0 (;@7;)
                  local.get 1
                  i32.load offset=8
                  local.tee 4
                  local.get 2
                  i32.store offset=12
                  local.get 2
                  local.get 4
                  i32.store offset=8
                  br 4 (;@3;)
                end
                block  ;; label = @7
                  block  ;; label = @8
                    local.get 1
                    i32.load offset=20
                    local.tee 4
                    i32.eqz
                    br_if 0 (;@8;)
                    local.get 1
                    i32.const 20
                    i32.add
                    local.set 5
                    br 1 (;@7;)
                  end
                  local.get 1
                  i32.load offset=16
                  local.tee 4
                  i32.eqz
                  br_if 3 (;@4;)
                  local.get 1
                  i32.const 16
                  i32.add
                  local.set 5
                end
                loop  ;; label = @7
                  local.get 5
                  local.set 7
                  local.get 4
                  local.tee 2
                  i32.const 20
                  i32.add
                  local.set 5
                  local.get 2
                  i32.load offset=20
                  local.tee 4
                  br_if 0 (;@7;)
                  local.get 2
                  i32.const 16
                  i32.add
                  local.set 5
                  local.get 2
                  i32.load offset=16
                  local.tee 4
                  br_if 0 (;@7;)
                end
                local.get 7
                i32.const 0
                i32.store
                br 3 (;@3;)
              end
              local.get 3
              i32.load offset=4
              local.tee 2
              i32.const 3
              i32.and
              i32.const 3
              i32.ne
              br_if 3 (;@2;)
              local.get 3
              local.get 2
              i32.const -2
              i32.and
              i32.store offset=4
              i32.const 0
              local.get 0
              i32.store offset=68112
              local.get 3
              local.get 0
              i32.store
              local.get 1
              local.get 0
              i32.const 1
              i32.or
              i32.store offset=4
              return
            end
            local.get 2
            local.get 5
            i32.store offset=8
            local.get 5
            local.get 2
            i32.store offset=12
            br 2 (;@2;)
          end
          i32.const 0
          local.set 2
        end
        local.get 6
        i32.eqz
        br_if 0 (;@2;)
        block  ;; label = @3
          block  ;; label = @4
            local.get 1
            local.get 1
            i32.load offset=28
            local.tee 5
            i32.const 2
            i32.shl
            local.tee 4
            i32.load offset=68408
            i32.ne
            br_if 0 (;@4;)
            local.get 4
            i32.const 68408
            i32.add
            local.get 2
            i32.store
            local.get 2
            br_if 1 (;@3;)
            i32.const 0
            i32.const 0
            i32.load offset=68108
            i32.const -2
            local.get 5
            i32.rotl
            i32.and
            i32.store offset=68108
            br 2 (;@2;)
          end
          block  ;; label = @4
            block  ;; label = @5
              local.get 6
              i32.load offset=16
              local.get 1
              i32.ne
              br_if 0 (;@5;)
              local.get 6
              local.get 2
              i32.store offset=16
              br 1 (;@4;)
            end
            local.get 6
            local.get 2
            i32.store offset=20
          end
          local.get 2
          i32.eqz
          br_if 1 (;@2;)
        end
        local.get 2
        local.get 6
        i32.store offset=24
        block  ;; label = @3
          local.get 1
          i32.load offset=16
          local.tee 4
          i32.eqz
          br_if 0 (;@3;)
          local.get 2
          local.get 4
          i32.store offset=16
          local.get 4
          local.get 2
          i32.store offset=24
        end
        local.get 1
        i32.load offset=20
        local.tee 4
        i32.eqz
        br_if 0 (;@2;)
        local.get 2
        local.get 4
        i32.store offset=20
        local.get 4
        local.get 2
        i32.store offset=24
      end
      local.get 1
      local.get 3
      i32.ge_u
      br_if 0 (;@1;)
      local.get 3
      i32.load offset=4
      local.tee 4
      i32.const 1
      i32.and
      i32.eqz
      br_if 0 (;@1;)
      block  ;; label = @2
        block  ;; label = @3
          block  ;; label = @4
            block  ;; label = @5
              block  ;; label = @6
                local.get 4
                i32.const 2
                i32.and
                br_if 0 (;@6;)
                block  ;; label = @7
                  local.get 3
                  i32.const 0
                  i32.load offset=68128
                  i32.ne
                  br_if 0 (;@7;)
                  i32.const 0
                  local.get 1
                  i32.store offset=68128
                  i32.const 0
                  i32.const 0
                  i32.load offset=68116
                  local.get 0
                  i32.add
                  local.tee 0
                  i32.store offset=68116
                  local.get 1
                  local.get 0
                  i32.const 1
                  i32.or
                  i32.store offset=4
                  local.get 1
                  i32.const 0
                  i32.load offset=68124
                  i32.ne
                  br_if 6 (;@1;)
                  i32.const 0
                  i32.const 0
                  i32.store offset=68112
                  i32.const 0
                  i32.const 0
                  i32.store offset=68124
                  return
                end
                block  ;; label = @7
                  local.get 3
                  i32.const 0
                  i32.load offset=68124
                  local.tee 6
                  i32.ne
                  br_if 0 (;@7;)
                  i32.const 0
                  local.get 1
                  i32.store offset=68124
                  i32.const 0
                  i32.const 0
                  i32.load offset=68112
                  local.get 0
                  i32.add
                  local.tee 0
                  i32.store offset=68112
                  local.get 1
                  local.get 0
                  i32.const 1
                  i32.or
                  i32.store offset=4
                  local.get 1
                  local.get 0
                  i32.add
                  local.get 0
                  i32.store
                  return
                end
                local.get 4
                i32.const -8
                i32.and
                local.get 0
                i32.add
                local.set 0
                local.get 3
                i32.load offset=12
                local.set 2
                block  ;; label = @7
                  local.get 4
                  i32.const 255
                  i32.gt_u
                  br_if 0 (;@7;)
                  block  ;; label = @8
                    local.get 2
                    local.get 3
                    i32.load offset=8
                    local.tee 5
                    i32.ne
                    br_if 0 (;@8;)
                    i32.const 0
                    i32.const 0
                    i32.load offset=68104
                    i32.const -2
                    local.get 4
                    i32.const 3
                    i32.shr_u
                    i32.rotl
                    i32.and
                    i32.store offset=68104
                    br 5 (;@3;)
                  end
                  local.get 2
                  local.get 5
                  i32.store offset=8
                  local.get 5
                  local.get 2
                  i32.store offset=12
                  br 4 (;@3;)
                end
                local.get 3
                i32.load offset=24
                local.set 8
                block  ;; label = @7
                  local.get 2
                  local.get 3
                  i32.eq
                  br_if 0 (;@7;)
                  local.get 3
                  i32.load offset=8
                  local.tee 4
                  local.get 2
                  i32.store offset=12
                  local.get 2
                  local.get 4
                  i32.store offset=8
                  br 3 (;@4;)
                end
                block  ;; label = @7
                  block  ;; label = @8
                    local.get 3
                    i32.load offset=20
                    local.tee 4
                    i32.eqz
                    br_if 0 (;@8;)
                    local.get 3
                    i32.const 20
                    i32.add
                    local.set 5
                    br 1 (;@7;)
                  end
                  local.get 3
                  i32.load offset=16
                  local.tee 4
                  i32.eqz
                  br_if 2 (;@5;)
                  local.get 3
                  i32.const 16
                  i32.add
                  local.set 5
                end
                loop  ;; label = @7
                  local.get 5
                  local.set 7
                  local.get 4
                  local.tee 2
                  i32.const 20
                  i32.add
                  local.set 5
                  local.get 2
                  i32.load offset=20
                  local.tee 4
                  br_if 0 (;@7;)
                  local.get 2
                  i32.const 16
                  i32.add
                  local.set 5
                  local.get 2
                  i32.load offset=16
                  local.tee 4
                  br_if 0 (;@7;)
                end
                local.get 7
                i32.const 0
                i32.store
                br 2 (;@4;)
              end
              local.get 3
              local.get 4
              i32.const -2
              i32.and
              i32.store offset=4
              local.get 1
              local.get 0
              i32.add
              local.get 0
              i32.store
              local.get 1
              local.get 0
              i32.const 1
              i32.or
              i32.store offset=4
              br 3 (;@2;)
            end
            i32.const 0
            local.set 2
          end
          local.get 8
          i32.eqz
          br_if 0 (;@3;)
          block  ;; label = @4
            block  ;; label = @5
              local.get 3
              local.get 3
              i32.load offset=28
              local.tee 5
              i32.const 2
              i32.shl
              local.tee 4
              i32.load offset=68408
              i32.ne
              br_if 0 (;@5;)
              local.get 4
              i32.const 68408
              i32.add
              local.get 2
              i32.store
              local.get 2
              br_if 1 (;@4;)
              i32.const 0
              i32.const 0
              i32.load offset=68108
              i32.const -2
              local.get 5
              i32.rotl
              i32.and
              i32.store offset=68108
              br 2 (;@3;)
            end
            block  ;; label = @5
              block  ;; label = @6
                local.get 8
                i32.load offset=16
                local.get 3
                i32.ne
                br_if 0 (;@6;)
                local.get 8
                local.get 2
                i32.store offset=16
                br 1 (;@5;)
              end
              local.get 8
              local.get 2
              i32.store offset=20
            end
            local.get 2
            i32.eqz
            br_if 1 (;@3;)
          end
          local.get 2
          local.get 8
          i32.store offset=24
          block  ;; label = @4
            local.get 3
            i32.load offset=16
            local.tee 4
            i32.eqz
            br_if 0 (;@4;)
            local.get 2
            local.get 4
            i32.store offset=16
            local.get 4
            local.get 2
            i32.store offset=24
          end
          local.get 3
          i32.load offset=20
          local.tee 4
          i32.eqz
          br_if 0 (;@3;)
          local.get 2
          local.get 4
          i32.store offset=20
          local.get 4
          local.get 2
          i32.store offset=24
        end
        local.get 1
        local.get 0
        i32.add
        local.get 0
        i32.store
        local.get 1
        local.get 0
        i32.const 1
        i32.or
        i32.store offset=4
        local.get 1
        local.get 6
        i32.ne
        br_if 0 (;@2;)
        i32.const 0
        local.get 0
        i32.store offset=68112
        return
      end
      block  ;; label = @2
        local.get 0
        i32.const 255
        i32.gt_u
        br_if 0 (;@2;)
        local.get 0
        i32.const 248
        i32.and
        i32.const 68144
        i32.add
        local.set 2
        block  ;; label = @3
          block  ;; label = @4
            i32.const 0
            i32.load offset=68104
            local.tee 4
            i32.const 1
            local.get 0
            i32.const 3
            i32.shr_u
            i32.shl
            local.tee 0
            i32.and
            br_if 0 (;@4;)
            i32.const 0
            local.get 4
            local.get 0
            i32.or
            i32.store offset=68104
            local.get 2
            local.set 0
            br 1 (;@3;)
          end
          local.get 2
          i32.load offset=8
          local.set 0
        end
        local.get 0
        local.get 1
        i32.store offset=12
        local.get 2
        local.get 1
        i32.store offset=8
        local.get 1
        local.get 2
        i32.store offset=12
        local.get 1
        local.get 0
        i32.store offset=8
        return
      end
      i32.const 31
      local.set 2
      block  ;; label = @2
        local.get 0
        i32.const 16777215
        i32.gt_u
        br_if 0 (;@2;)
        local.get 0
        i32.const 38
        local.get 0
        i32.const 8
        i32.shr_u
        i32.clz
        local.tee 2
        i32.sub
        i32.shr_u
        i32.const 1
        i32.and
        local.get 2
        i32.const 1
        i32.shl
        i32.or
        i32.const 62
        i32.xor
        local.set 2
      end
      local.get 1
      local.get 2
      i32.store offset=28
      local.get 1
      i64.const 0
      i64.store offset=16 align=4
      local.get 2
      i32.const 2
      i32.shl
      i32.const 68408
      i32.add
      local.set 5
      block  ;; label = @2
        block  ;; label = @3
          block  ;; label = @4
            block  ;; label = @5
              i32.const 0
              i32.load offset=68108
              local.tee 4
              i32.const 1
              local.get 2
              i32.shl
              local.tee 3
              i32.and
              br_if 0 (;@5;)
              local.get 5
              local.get 1
              i32.store
              i32.const 0
              local.get 4
              local.get 3
              i32.or
              i32.store offset=68108
              i32.const 8
              local.set 0
              i32.const 24
              local.set 2
              br 1 (;@4;)
            end
            local.get 0
            i32.const 0
            i32.const 25
            local.get 2
            i32.const 1
            i32.shr_u
            i32.sub
            local.get 2
            i32.const 31
            i32.eq
            select
            i32.shl
            local.set 2
            local.get 5
            i32.load
            local.set 5
            loop  ;; label = @5
              local.get 5
              local.tee 4
              i32.load offset=4
              i32.const -8
              i32.and
              local.get 0
              i32.eq
              br_if 2 (;@3;)
              local.get 2
              i32.const 29
              i32.shr_u
              local.set 5
              local.get 2
              i32.const 1
              i32.shl
              local.set 2
              local.get 4
              local.get 5
              i32.const 4
              i32.and
              i32.add
              local.tee 3
              i32.load offset=16
              local.tee 5
              br_if 0 (;@5;)
            end
            local.get 3
            i32.const 16
            i32.add
            local.get 1
            i32.store
            i32.const 8
            local.set 0
            i32.const 24
            local.set 2
            local.get 4
            local.set 5
          end
          local.get 1
          local.set 4
          local.get 1
          local.set 3
          br 1 (;@2;)
        end
        local.get 4
        i32.load offset=8
        local.tee 5
        local.get 1
        i32.store offset=12
        local.get 4
        local.get 1
        i32.store offset=8
        i32.const 0
        local.set 3
        i32.const 24
        local.set 0
        i32.const 8
        local.set 2
      end
      local.get 1
      local.get 2
      i32.add
      local.get 5
      i32.store
      local.get 1
      local.get 4
      i32.store offset=12
      local.get 1
      local.get 0
      i32.add
      local.get 3
      i32.store
      i32.const 0
      i32.const 0
      i32.load offset=68136
      i32.const -1
      i32.add
      local.tee 1
      i32.const -1
      local.get 1
      select
      i32.store offset=68136
    end)
  (func (;22;) (type 1))
  (func (;23;) (type 1)
    call 22
    call 22)
  (func (;24;) (type 0) (param i32) (result i32)
    local.get 0
    call 9
    call 23)
  (func (;25;) (type 0) (param i32) (result i32)
    local.get 0
    call 17
    call 23)
  (func (;26;) (type 7) (param i32)
    local.get 0
    call 20
    call 23)
  (table (;0;) 1 1 funcref)
  (global (;0;) (mut i32) (i32.const 65536))
  (export "check_flag" (func 24))
  (export "malloc" (func 25))
  (export "free" (func 26))
  (start 1)
  (data (;0;) (i32.const 65536) "debugger\00.toString().replaceAll(/\5cn| /g,'').length\00")
  (data (;1;) (i32.const 65600) "\bc\b89\0di\d4\aaJ\17DO\82\13\d5!\91\a1\beh\1c;\d4\a7\18\1bF^\92\08\dbl\8c\e1\ea;\0d2\89\da\006\00\00\00\00\00\00\00\07\00\00\00\09\00\00\00\0a\00\00\00\12\00\00\00\08\00\00\00\07\00\00\00\07\00\00\00\07\00\00\00\04\00\00\00\06\00\00\00\08\00\00\00\07\00\00\00\0c\00\00\00\08\00\00\00\05\00\00\00\09\00\00\00\0a\00\00\00\0e\00\00\00\11\00\00\00\0c\00\00\00\0c\00\00\00\0d\00\00\00\0f\00\00\00\0a\00\00\00\12\00\00\00\19\00\00\00\16\00\00\00\17\00\00\00\04\00\00\00\10\00\00\00\0d\00\00\00\0c\00\00\00\0e\00\00\00\0d\00\00\00\14\00\00\00\11\00\00\00\11\00\00\00\0c\00\00\00\0a\00\00\00\0e\00\00\00\1a\00\00\00\07\00\00\00\0d\00\00\00\06\00\00\00\0d\00\00\00\0c\00\00\00\11\00\00\00\12\00\00\00\17\00\00\00\0a\00\00\00\12\00\00\00\0f\00\00\00\16\00\00\00\10\00\00\00\00\00\00\00\00\00\00\00\bf\a3.I}\83\da\a6\bc\dc\0c\14;\1cyh|\eb\de\a0`H\04\985\a4\ac\a5#X\7f\91\b4Lx\02&\09\ce\c6]\1b\83\02\8b(H\c6M\09\e5\ba\a6\ab6Du\95\aeW\0a'\1b0=-F]7@X\af\d0\fd\e8\e7\1ds\a4\a5#Lf\9d\b5VVWX\9e\14\94'\86\a4\ca\deP)O_\beW\f8\a0\a33Y}\86\a38\17\c0\ca\dd\d0jo<)\e5\8f\1c(K\eeMFX\bb\a92Hw\9a\da\81\a5f\c2\9c|\aa\f0\d9Q\13\8eY\08\cd\b3\c0\1b\bc\ae\b8!@w\87\da\0e\b3\81\cf\fd\c4\b0*\ce\dc\d0.\fd.\9aJ\d5m4\b8\ab2H|\80\da3'>\7f\0d\98= {\bbND\a7\860l\d5\17b\bc\a50-)u\c5\b2\0fV)\d8\fe\d2\b4\80\e8\03\e5\084\09ss\e1%\a9\a6%_f\f4\e3P(\ba\ac1\f1\9bAx\10\9d\f9\c5\cdr\b8\98\b6[\ab\a5.K{\86\b78\87\0e\a7\88\05\89.\f6f.1\9b~\11\e6\b9\84\e6\b8\b8/@b\80\da\f8\80\03\0a\e1\81\02\bd\a8f9\90\a14_\caQ\ad\da\80\9e\0daW\98\bfU\1dI^\f1\e4d\9co\c4\efh\91\e6\de\cd\d1%G\8d\a6%@w\9a\ae8\92\ba\e5C\d3\9dw\aez\8dP\f8n\1fk!\af\82\86\a5$H\12\ee\fb\91\b6\18v\dd>\d3\ff-\05q\d1\a2\9e2|\ab{\f2\8c\a5#X\7f\91\b4Lx\8a\bf\09l_#<\81\eaN\7f\98\c1\07\8f\e5\dd\8c\85\0d}s\86\a9]\0a'\d3\e1[\03\f6\f7\e5\c8\fd\b4\e4\cc\cd\eeP\84\90\87\0c~w\86\b3Y\14NP\94\12\fb=C\a1z\15kUm\b2\81_-\85\bf4Lf\9d\b5V7EY\94\12\8d!\9b\c8\d7\b1\b0\a3\a9J\f9_\16\8b\bf3Y}\99\9fN\1dI^\f1\d6\c7Z&\7f\c56\1d\cb%Awmj\8d\bc%Cf\a7\b5M\0aDO\f1\1a\e2\ed\eb\16\81\98\bf@\80?!K0\a4\a5#L~\a7\aeW\0aFM\94`\1d\1b\f7k\f8\90dK \9dl@W\bb\af3^{\9b\b4k\0cHX\90\07\9eDX\d1\87\b4R\f71r\d7u2\a1\a4$Hj\91\be|:'\13\08A\ea'd\be\9b\e5}\7f\a8\a4\8c\f5\e8\80\9e\0daQ\95\b4N\19To\9d\05\96!\87\bc\caT\91\8a\1c7rD}\8b\ab.[s\87\88]\16CO\83\09\95#\aa\a7\a44Hj\80\e8|x)\9f\af\22j^\a6\bfV\1cBX\98\0e\9c\07\86\a6\be%Uf\f4Z*<g\9f\af\22j^\c6\88]\16CO\83\09\95#\aa\a7\a44Hj\80\daO{\80\8f\9a\15-\1b\15\b7\baq\ae\a7\afGU\e2\f0\86F\09\b6\b4\cc1\f7\afH\87\ac&^q\86\bf]\16dK\9f\16\9a7\e9\c7\95\d2o\a65\b0@z;\85\af$Ds\b0\bfN\11DO\82`\ba\ab~\f9CFk\98\97\97\a9\bfZ\85\af$Ds\a7\aeJ\1dFG\f1\a1,\afn\1c\bf\ab>\92\da\a4\dd~\cc\85\af$Ds\a6\bf[\17UN\94\12\fb\acF\cc\9b>F\d5V\15\13\9a\f5\89\bf$D}\b7\b5V\0cBR\85`\8f\fe5\95U\bd\86R\92t\b9\eb@\87\ac&A{\9a\bfy\0dCC\9e#\94*\9d\ad\b24-1t\d3\d2fQ\80\9e\0daS\81\beQ\17bF\94\0d\9e*\9d\c8\f0\c3\a8\8c,)?tL\80\9e\0daD\9d\be]\17bF\94\0d\9e*\9d\c8*\90\fa\85ev\11\f9n\81\a7!Jw\b6\b3L\15FZ\f1B\95\be>Y\01O\8fg\c8\93$\f7\95\81\a7!Jw\b0\bbL\19'\0a\f1\a2JL\e6\be\b8\d1H\f1\d2\88\c0\069\9b\af2[{\97\bfo\17UA\94\12\fb\a4Z\19\8c\9c\876\e9\bd\b1_t\9b\af2[{\97\bfo\17UA\94\12\a9!\8e\a1\b94_s\80\b3W\16'\ab\ab#Ew\87\dafp\f8\15\e5t\8cM\05\e9x\9d\dd\bf\e1\89`\eb\df\8b\ab#Ew\a7\aeW\0aFM\94`p\14\9fV\84\01\ca\d4\9b\ee\22\83\b8\8b\ab#Ew\f4\d9\f7Q\b7\fb_Di\e8Pp\99tI\f8\db\09P\ad\1d\86\a54Dt\9d\b9Y\0cNE\9f`.\b6ZJ\22\aaF9Yi%\db\1d\98\bf3E_\95\b4Y\1fBX\f1\d1\9e\16\9d\1bc\f3\f1\8d\00\91\15\03\0b\98\bf3EA\81\b8K\1bUC\81\14\92+\87\c8\a1$\be\80\9a\de\8e\94\a3\8c\af6Dq\91\97W\0cNE\9f%\8d!\87\bc\caL\93 cGRA,\8c\af6Dq\91\95J\11BD\85\01\8f-\86\a6\8f6H|\80\da\ae\14\1e\8b\a6)]p\9b\bbJ\1c'*\96\82\7f\b9\88\87(i=\da\1a\c3\c0\91\ea\9a\9e\03}w\91\a8{\17ID\94\03\8f-\86\a6\ca\82\92\d7\e7\c8k\9f{\9a\9e\03is\80\bb{\10FD\9f\05\97D\7f\87\adN\a7\85\81\17\c3\19d\9a\9e\03~w\87\a9Q\17In\94\13\986\80\b8\be)B|\f4\ce\9f\06\f7\9a\9e\03dq\91\99Y\16CC\95\01\8f!\e9D\a6\a4sd\9b\e28lC\00\00\00\00\18g\17:\d5GM\e1$`\1b\a0\e2\ed\f1F\ac\af\22Xu\93\bfJx\00\00\00\00\00\00\00\bf\a3.I}\83\f4J\1dS_\83\0e\d3,\c1\ac\a5#X\7f\91\b4LVV_\94\12\82\17\8c\a4\af#Y}\86\9bT\14\0f\0d\82\03\89-\99\bc\ediv#\a9\f4L\1d_^\b2\0f\950\8c\a6\belI}\97\afU\1dI^\df\11\8e!\9b\b1\99%Aw\97\aeW\0afF\9dH\dcn\ce\e1\91up<\97\b5V\0cBD\85_\d57\99\a4\a34\055\d4\fd\11#\16w\ceN\88(\80\ab\afh\15>\d9\eb\11\04[\0d\b6\0e\c3\02\90\8b\f9%\1fp\c6\a0sWWk\a9\01\cb\0c\b1\80\85\1aLW\95\edbIO\18\b5\02\ba>\b3\87\f8utJ\9f\e7\1fQ\0e*\00\00\00\00\00\e0\be9]w\9b\bc\18\1fKE\93\01\97m\c7\a4\af.Jf\9c\da\00\00\00\00\00\00\00\00\00\d0\a7`\d8\9dK:\0d\a2S\1a[)\f1\c8\daO\ac\9f\9ak\0a\a1\90+\ae\fcp\9e`}\9a\8bUZ\d4\ff\ff\ff\ff\ff\ff\ff\ff\aaU\aaU"))
