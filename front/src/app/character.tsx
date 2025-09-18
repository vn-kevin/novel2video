'use client'

import React, {useEffect, useState} from 'react'
import {showToast} from "@/app/toast";
import {ToastContainer} from "react-toastify";

interface Character {
    name: string;
    description: string;
    seed: number;
    preview_image: string;
    created_at?: number;
    updated_at?: number;
}

export default function CharacterExtractor() {
    const [roles, setRoles] = useState<Record<string, Character | string>>({})
    const [editedDescriptions, setEditedDescriptions] = useState<Record<string, string>>({})
    const [isLoading, setIsLoading] = useState(false)

    useEffect(() => {
        showToast("提取本地角色");
        extractRoles(true);
    }, []);

    const extractRoles = async (isLocal: boolean) => {
        setIsLoading(true)
        try {
            const endpoint = isLocal
                ? 'http://localhost:1198/api/novel/characters/local'
                : 'http://localhost:1198/api/novel/characters'
            const response = await fetch(endpoint)
            const data = await response.json()
            if (response.status == 40401) {
                showToast("本地没有角色");
                return
            }
            setRoles(data)
            setEditedDescriptions({})
        } catch (error) {
            showToast("失败");
            console.error('Failed to extract roles:', error)
        } finally {
            setIsLoading(false)
        }
    }

    const handleDescriptionChange = (roleName: string, newDescription: string) => {
        setEditedDescriptions(prev => ({
            ...prev,
            [roleName]: newDescription
        }))
    }

    const generateRandomDescription = async (roleName: string) => {
        try {
            const response = await fetch('http://localhost:1198/api/novel/characters/random')
            const randomDescription = await response.json()
            setEditedDescriptions(prev => ({
                ...prev,
                [roleName]: randomDescription
            }))
            showToast("成功");
        } catch (error) {
            showToast("失败");
            console.error('Failed to generate random description:', error)
        }
    }

    const generateCharacterPreview = async (roleName: string) => {
        try {
            setIsLoading(true)
            const description = editedDescriptions[roleName] || (typeof roles[roleName] === 'object' ? roles[roleName].description : roles[roleName])

            if (!description || typeof description !== 'string') {
                showToast("请先设置角色描述")
                return
            }

            const response = await fetch('http://localhost:1198/api/novel/characters/preview', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    character_name: roleName,
                    description: description
                }),
            })

            if (response.ok) {
                const result = await response.json()
                // 更新角色数据
                setRoles(prev => ({
                    ...prev,
                    [roleName]: result.character
                }))
                showToast("预览生成成功")
            } else {
                showToast("预览生成失败")
            }
        } catch (error) {
            showToast("预览生成失败")
            console.error('Failed to generate character preview:', error)
        } finally {
            setIsLoading(false)
        }
    }

    const saveChanges = async () => {
        setIsLoading(true)
        try {
            await fetch('http://localhost:1198/api/novel/characters', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(editedDescriptions),
            })
            setRoles(prev => {
                const newRoles = { ...prev }
                Object.entries(editedDescriptions).forEach(([name, description]) => {
                    if (newRoles[name]) {
                        newRoles[name] = description
                    }
                })
                return newRoles
            })
            showToast("成功");
        } catch (error) {
            showToast("失败");
            console.error('Failed to save changes:', error)
        } finally {
            setIsLoading(false)
        }
    }

    return (
        <div style={{
            fontFamily: 'Arial, sans-serif',
            maxWidth: '800px',
            margin: '0 auto',
            padding: '20px',
            backgroundColor: '#f7f7f7',
            borderRadius: '8px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
        }}>
            <h1 style={{
                textAlign: 'center',
                marginBottom: '20px',
                color: '#000000'
            }}>生成中文prompts之后提取里面的角色，用于文生图时锁定人物</h1>
            <div style={{
                display: 'flex',
                justifyContent: 'center',
                gap: '10px',
                marginBottom: '20px'
            }}>
                <button
                    onClick={() => extractRoles(true)}
                    disabled={isLoading}
                    style={{
                        padding: '10px 20px',
                        fontSize: '16px',
                        backgroundColor: '#1a1a1a',
                        color: 'white',
                        border: 'none',
                        borderRadius: '5px',
                        cursor: 'pointer',
                        transition: 'background-color 0.3s'
                    }}
                >
                    {isLoading ? '加载中...' : '提取本地描述'}
                </button>
                <button
                    onClick={() => extractRoles(false)}
                    disabled={isLoading}
                    style={{
                        padding: '10px 20px',
                        fontSize: '16px',
                        backgroundColor: '#1a1a1a',
                        color: 'white',
                        border: 'none',
                        borderRadius: '5px',
                        cursor: 'pointer',
                        transition: 'background-color 0.3s'
                    }}
                >
                    {isLoading ? '加载中...' : '提取角色'}
                </button>
            </div>
            {Object.entries(roles).map(([name, characterData]) => {
                const character = typeof characterData === 'object' ? characterData : { name, description: characterData, seed: 0, preview_image: '' }
                const currentDescription = editedDescriptions[name] ?? character.description

                return (
                    <div key={name} style={{
                        marginBottom: '20px',
                        border: '1px solid #bdc3c7',
                        padding: '15px',
                        borderRadius: '5px',
                        backgroundColor: 'white'
                    }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                            <h3 style={{
                                margin: '0',
                                color: '#000000'
                            }}>{name}</h3>
                            {character.seed > 0 && (
                                <span style={{
                                    fontSize: '12px',
                                    color: '#666',
                                    backgroundColor: '#f0f0f0',
                                    padding: '2px 6px',
                                    borderRadius: '3px'
                                }}>
                                    种子: {character.seed}
                                </span>
                            )}
                        </div>

                        {/* 预览图片 */}
                        {character.preview_image && (
                            <div style={{ marginBottom: '10px' }}>
                                <img
                                    src={`http://localhost:1198${character.preview_image}`}
                                    alt={`${name} 预览`}
                                    style={{
                                        maxWidth: '200px',
                                        maxHeight: '200px',
                                        borderRadius: '5px',
                                        border: '1px solid #ddd'
                                    }}
                                />
                            </div>
                        )}

                        <textarea
                            value={currentDescription}
                            onChange={(e) => handleDescriptionChange(name, e.target.value)}
                            style={{
                                width: '100%',
                                minHeight: '100px',
                                padding: '10px',
                                marginBottom: '10px',
                                borderRadius: '5px',
                                border: '1px solid #bdc3c7',
                                backgroundColor: '#f8f8f8',
                                color: '#000000',
                                fontSize: '14px',
                                resize: 'vertical'
                            }}
                        />

                        <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                            <button
                                onClick={() => generateRandomDescription(name)}
                                style={{
                                    padding: '5px 10px',
                                    fontSize: '14px',
                                    backgroundColor: '#1a1a1a',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '5px',
                                    cursor: 'pointer',
                                    transition: 'background-color 0.3s'
                                }}
                            >
                                生成随机描述
                            </button>
                            <button
                                onClick={() => generateCharacterPreview(name)}
                                disabled={isLoading || !currentDescription}
                                style={{
                                    padding: '5px 10px',
                                    fontSize: '14px',
                                    backgroundColor: isLoading ? '#ccc' : '#4CAF50',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '5px',
                                    cursor: isLoading ? 'not-allowed' : 'pointer',
                                    transition: 'background-color 0.3s'
                                }}
                            >
                                {isLoading ? '生成中...' : '生成预览'}
                            </button>
                        </div>
                    </div>
                )
            })}
            {Object.keys(roles).length > 0 && (
                <button
                    onClick={saveChanges}
                    disabled={isLoading || Object.keys(editedDescriptions).length === 0}
                    style={{
                        padding: '10px 20px',
                        fontSize: '16px',
                        backgroundColor: '#1a1a1a',
                        color: 'white',
                        border: 'none',
                        borderRadius: '5px',
                        cursor: 'pointer',
                        transition: 'background-color 0.3s',
                        display: 'block',
                        margin: '0 auto'
                    }}
                >
                    {isLoading ? '保存中...' : '保存修改'}
                </button>
            )}
            <ToastContainer />
        </div>
    )
}